"""Validated XDG-backed user settings."""
import json
import os
from pathlib import Path

DEFAULTS = json.loads((Path(__file__).with_name("defaults.json")).read_text())
CONFIG_HOME = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
CONFIG_PATH = CONFIG_HOME / "berrycore" / "settings.json"

def load_settings():
    try:
        data = json.loads(CONFIG_PATH.read_text())
    except (OSError, ValueError):
        data = {}
    result = dict(DEFAULTS)
    for key, value in data.items():
        if key in result and isinstance(value, type(result[key])):
            result[key] = value
    result["refresh_interval"] = max(0.5, min(10.0, float(result["refresh_interval"])))
    result["graph_history"] = max(10, min(300, int(result["graph_history"])))
    return result

def save_settings(settings):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(settings, indent=2) + "\n")
