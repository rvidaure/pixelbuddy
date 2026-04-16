# Pixel Buddy

**A portable pixel art studio for Raspberry Pi Zero 2 W + E-Ink display.**

Draw pixel icons from your phone's browser or directly on the e-ink screen with physical buttons. Your art persists across reboots, powered by a PiSugar2 battery for fully untethered creativity.

---

## Features

- **Web Editor** — Draw from any device on your network with a mobile-optimized touch interface
- **On-Device Editor** — Draw directly on the e-ink display using a d-pad and buttons (Game Boy style)
- **Flexible Grid Sizes** — 8×8, 16×16, 32×32, 48×48, or 64×64
- **Black & White** — Designed for e-ink; what you draw is what you see on the display
- **Shared Icon Library** — Icons saved from either editor are available in both
- **Push to Display** — One tap to send your art to the e-ink screen
- **Tools** — Draw, fill, flip, invert, undo (40 levels)
- **Simulation Mode** — Develop and test on any machine without Pi hardware
- **Button-Ready Architecture** — GPIO input abstraction with configurable pin mapping

## Hardware

| Component | Model |
|---|---|
| Board | Raspberry Pi Zero 2 W |
| Display | Waveshare 2.13inch E-Ink Display (V4) |
| Battery | PiSugar2 |
| Input (optional) | 6× momentary push buttons (d-pad + A/B) |

## Screenshots

<!-- Replace these with actual screenshots of your build -->
<!-- ![Web Editor](screenshots/web-editor.png) -->
<!-- ![Device Editor](screenshots/device-on-eink.jpg) -->
<!-- ![Hardware](screenshots/hardware-assembled.jpg) -->

*Screenshots coming soon — build in progress!*

## Setup

### 1. Enable SPI

```bash
sudo raspi-config
# Interface Options → SPI → Enable
sudo reboot
```

### 2. Install Waveshare drivers

```bash
sudo apt-get update
sudo apt-get install -y python3-pip python3-pil python3-numpy
git clone https://github.com/waveshare/e-Paper.git
cd e-Paper/RaspberryPi_JetsonNano/python
sudo python3 setup.py install
```

### 3. Install PixelInk

```bash
git clone https://github.com/YOUR_USERNAME/pixel-ink.git
cd pixel-ink
pip install -r requirements.txt
```

### 4. Run

**Web editor** (access from phone/computer):

```bash
python3 app.py
```

Open `http://<your-pi-ip>:8080` on any device on the same network.

**On-device editor** (draw with buttons on e-ink):

```bash
python3 device_editor.py
```

## On-Device Button Wiring

Wire 6 momentary buttons between GPIO and GND. Internal pull-ups are enabled.

```
         ┌─────┐
    UP ──┤ GP5 │
  DOWN ──┤ GP6 │
  LEFT ──┤ GP13│
 RIGHT ──┤ GP19│
     A ──┤ GP26│
     B ──┤ GP21│
         └──┬──┘
            │
           GND
```

Custom pins:

```bash
python3 device_editor.py --pin-up 17 --pin-down 27 --pin-a 22 --pin-b 23
```

## Controls

### Web Editor

| Action | Touch / Mouse | Keyboard |
|---|---|---|
| Draw | Tap / drag on canvas | — |
| Black | Tap black swatch | `1` |
| White (erase) | Tap white swatch | `2` |
| Draw tool | Tap "Draw" | `D` |
| Fill tool | Tap "Fill" | `F` |
| Undo | Tap ↩ | `Ctrl+Z` |
| Save | Tap "Save" | `Ctrl+S` |
| Push to display | Tap ⚡ Push | — |
| Gallery | Tap ☰ | — |

### On-Device Editor

| Button | Drawing | Menu | Gallery |
|---|---|---|---|
| D-pad | Move cursor | Scroll actions | Scroll list |
| A | Toggle pixel | Execute action | Load icon |
| B | Open menu | Close menu | Back |

**Menu actions:** draw, save, load, clear, new 8×8 / 16×16 / 32×32

## Auto-Start on Boot (Optional)

Create `/etc/systemd/system/pixelink.service`:

```ini
[Unit]
Description=PixelInk Web Editor
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/pi/pixel-ink/app.py
WorkingDirectory=/home/pi/pixel-ink
User=pi
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable pixelink
sudo systemctl start pixelink
```

## Project Structure

```
pixel-ink/
├── app.py                # Flask server + REST API
├── device_editor.py      # On-device e-ink editor
├── requirements.txt
├── icons/                # Saved icons (JSON, shared between editors)
├── templates/
│   └── index.html        # Mobile-optimized web pixel editor
└── lib/
    ├── display.py        # E-ink display driver (auto-detects hardware)
    ├── storage.py        # Icon persistence
    └── buttons.py        # GPIO button input abstraction
```

## API

The web editor communicates via a REST API, which you can also use to build your own tools:

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/icons` | List all saved icons |
| `POST` | `/api/icons` | Save/update an icon |
| `GET` | `/api/icons/:id` | Get icon with pixel data |
| `DELETE` | `/api/icons/:id` | Delete an icon |
| `POST` | `/api/display/push` | Push pixel data to e-ink |
| `POST` | `/api/display/clear` | Clear the display |
| `GET` | `/api/display/info` | Display dimensions and sim status |

## Development

On a non-Pi machine everything runs in **simulation mode** — the e-ink display renders to `/tmp/pixelink_preview.png` instead of hardware. The web editor works identically.

```bash
pip install flask Pillow
python3 app.py
# Open http://localhost:8080
```

## License

MIT
