"""
E-Ink display driver for Waveshare 2.13" V4 on Raspberry Pi.

Falls back to a simulated mode when the Waveshare library isn't available
(i.e. when developing on a non-Pi machine).
"""

import logging

log = logging.getLogger(__name__)

# Display dimensions for 2.13" Waveshare
EPD_WIDTH = 122
EPD_HEIGHT = 250

try:
    from PIL import Image, ImageDraw
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from waveshare_epd import epd2in13_V4
    HAS_EPD = True
except ImportError:
    HAS_EPD = False
    log.info("Waveshare EPD library not found — running in simulation mode.")


class EInkDisplay:
    """
    Abstraction over the Waveshare 2.13" e-ink display.
    Automatically detects whether real hardware is present.
    """

    def __init__(self):
        self.epd = None
        self.simulated = not HAS_EPD

        if not self.simulated:
            try:
                self.epd = epd2in13_V4.EPD()
                self.epd.init()
                self.epd.Clear(0xFF)
                self.epd.sleep()
                log.info("E-ink display initialised.")
            except Exception as e:
                log.warning(f"Failed to init EPD, falling back to simulation: {e}")
                self.simulated = True

    # ------------------------------------------------------------------

    def info(self) -> dict:
        return {
            "width": EPD_WIDTH,
            "height": EPD_HEIGHT,
            "simulated": self.simulated,
        }

    # ------------------------------------------------------------------

    def show_icon(self, pixels: list[int], width: int, height: int, scale: int = 0):
        """
        Render a pixel grid (flat list of 0=white, 1=black) onto the display.
        The icon is centered on screen. `scale` 0 = auto-fit.
        """
        if not HAS_PIL:
            log.info(f"[SIM] Would display {width}x{height} icon")
            return

        # Determine scale factor
        if scale <= 0:
            scale = min(EPD_WIDTH // width, EPD_HEIGHT // height)
            scale = max(1, scale)

        # Build image
        img = Image.new("1", (EPD_WIDTH, EPD_HEIGHT), 255)  # white background
        draw = ImageDraw.Draw(img)

        # Center offset
        icon_w = width * scale
        icon_h = height * scale
        ox = (EPD_WIDTH - icon_w) // 2
        oy = (EPD_HEIGHT - icon_h) // 2

        for y in range(height):
            for x in range(width):
                idx = y * width + x
                if idx < len(pixels) and pixels[idx]:
                    draw.rectangle(
                        [ox + x * scale, oy + y * scale,
                         ox + (x + 1) * scale - 1, oy + (y + 1) * scale - 1],
                        fill=0,  # black
                    )

        if self.simulated:
            # Save preview image for debugging
            img.save("/tmp/pixelink_preview.png")
            log.info("[SIM] Preview saved to /tmp/pixelink_preview.png")
        else:
            self._push_image(img)

    def clear(self):
        if self.simulated:
            log.info("[SIM] Display cleared")
            return
        try:
            self.epd.init()
            self.epd.Clear(0xFF)
            self.epd.sleep()
        except Exception as e:
            log.error(f"Clear failed: {e}")
            raise

    # ------------------------------------------------------------------

    def _push_image(self, img: "Image.Image"):
        """Send a PIL Image to the real EPD."""
        try:
            self.epd.init()
            self.epd.displayPartBaseImage(self.epd.getbuffer(img))
            self.epd.sleep()
        except Exception as e:
            log.error(f"Display push failed: {e}")
            raise
