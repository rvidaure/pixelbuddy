#!/usr/bin/env python3
"""
PixelInk — A pixel art editor for Raspberry Pi + Waveshare 2.13" E-Ink display.
Serves a web-based pixel editor and pushes icons to the e-ink screen.
"""

import os
import json
import time
import uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory

from lib.storage import IconStorage
from lib.display import EInkDisplay

app = Flask(__name__)
storage = IconStorage(os.path.join(os.path.dirname(__file__), "icons"))
display = EInkDisplay()

# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")

# ---------------------------------------------------------------------------
# API: Icons
# ---------------------------------------------------------------------------

@app.route("/api/icons", methods=["GET"])
def list_icons():
    """List all saved icons."""
    icons = storage.list_all()
    return jsonify(icons)


@app.route("/api/icons", methods=["POST"])
def save_icon():
    """Save a new icon or update an existing one."""
    data = request.get_json()
    if not data or "pixels" not in data or "width" not in data or "height" not in data:
        return jsonify({"error": "pixels, width, and height are required"}), 400

    icon_id = data.get("id") or str(uuid.uuid4())[:8]
    icon = {
        "id": icon_id,
        "name": data.get("name", f"icon-{icon_id}"),
        "width": int(data["width"]),
        "height": int(data["height"]),
        "pixels": data["pixels"],  # flat list of 0/1
        "created": data.get("created", datetime.now().isoformat()),
        "modified": datetime.now().isoformat(),
    }
    storage.save(icon)
    return jsonify(icon), 201


@app.route("/api/icons/<icon_id>", methods=["GET"])
def get_icon(icon_id):
    icon = storage.load(icon_id)
    if not icon:
        return jsonify({"error": "not found"}), 404
    return jsonify(icon)


@app.route("/api/icons/<icon_id>", methods=["DELETE"])
def delete_icon(icon_id):
    storage.delete(icon_id)
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# API: Display
# ---------------------------------------------------------------------------

@app.route("/api/display/push", methods=["POST"])
def push_to_display():
    """Push an icon to the e-ink display."""
    data = request.get_json()
    if not data or "pixels" not in data:
        return jsonify({"error": "pixels required"}), 400

    width = int(data.get("width", 16))
    height = int(data.get("height", 16))
    pixels = data["pixels"]
    scale = int(data.get("scale", 0))  # 0 = auto

    try:
        display.show_icon(pixels, width, height, scale=scale)
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/display/clear", methods=["POST"])
def clear_display():
    """Clear the e-ink display."""
    try:
        display.clear()
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/display/info", methods=["GET"])
def display_info():
    """Get display information."""
    return jsonify(display.info())


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
