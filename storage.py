"""
Icon storage — saves/loads pixel art icons as JSON files.
"""

import os
import json
import glob


class IconStorage:
    def __init__(self, directory: str):
        self.directory = directory
        os.makedirs(directory, exist_ok=True)

    def _path(self, icon_id: str) -> str:
        # Sanitise to prevent path traversal
        safe_id = "".join(c for c in icon_id if c.isalnum() or c in "-_")
        return os.path.join(self.directory, f"{safe_id}.json")

    def save(self, icon: dict):
        with open(self._path(icon["id"]), "w") as f:
            json.dump(icon, f)

    def load(self, icon_id: str) -> dict | None:
        path = self._path(icon_id)
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return json.load(f)

    def delete(self, icon_id: str):
        path = self._path(icon_id)
        if os.path.exists(path):
            os.remove(path)

    def list_all(self) -> list[dict]:
        icons = []
        for path in sorted(glob.glob(os.path.join(self.directory, "*.json"))):
            try:
                with open(path) as f:
                    icon = json.load(f)
                    # Return summary (no pixel data) for listing
                    icons.append({
                        "id": icon["id"],
                        "name": icon["name"],
                        "width": icon["width"],
                        "height": icon["height"],
                        "created": icon.get("created", ""),
                        "modified": icon.get("modified", ""),
                    })
            except (json.JSONDecodeError, KeyError):
                continue
        return icons
