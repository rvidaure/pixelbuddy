"""
Input abstraction — plug in physical buttons later.

Usage:
    handler = ButtonInput(pin_map={"up": 5, "down": 6, "left": 13, "right": 19, "a": 26, "b": 21})
    handler.on("a", lambda: print("A pressed"))
    handler.start()           # non-blocking, runs in a thread
    handler.stop()

When running without RPi.GPIO (dev machine), this module is a no-op.
"""

import logging
import threading

log = logging.getLogger(__name__)

try:
    import RPi.GPIO as GPIO
    HAS_GPIO = True
except ImportError:
    HAS_GPIO = False


class ButtonInput:
    """
    Listens for physical button presses on GPIO pins.
    Falls back gracefully when GPIO is unavailable.
    """

    def __init__(self, pin_map: dict[str, int] | None = None):
        """
        pin_map: mapping of button name -> BCM GPIO pin number.
        Example: {"up": 5, "down": 6, "left": 13, "right": 19, "a": 26, "b": 21}
        """
        self.pin_map = pin_map or {}
        self.callbacks: dict[str, list] = {}
        self._running = False

    def on(self, button_name: str, callback):
        """Register a callback for a button press."""
        self.callbacks.setdefault(button_name, []).append(callback)

    def start(self):
        if not HAS_GPIO or not self.pin_map:
            log.info("GPIO not available or no pins configured — button input disabled.")
            return

        GPIO.setmode(GPIO.BCM)
        for name, pin in self.pin_map.items():
            GPIO.setup(pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
            GPIO.add_event_detect(
                pin, GPIO.FALLING,
                callback=lambda ch, n=name: self._fire(n),
                bouncetime=250,
            )
        self._running = True
        log.info(f"Button input started on pins: {self.pin_map}")

    def stop(self):
        if self._running and HAS_GPIO:
            GPIO.cleanup()
            self._running = False

    def _fire(self, name: str):
        for cb in self.callbacks.get(name, []):
            try:
                cb()
            except Exception as e:
                log.error(f"Button callback error ({name}): {e}")
