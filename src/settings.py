import json
import sys
from pathlib import Path

MODIFIERS = {"Ctrl": "<ctrl>", "Alt": "<alt>", "Shift": "<shift>"}

KEYS = {letter: letter for letter in "abcdefghijklmnopqrstuvwxyz"}
KEYS.update({f"F{i}": f"<f{i}>" for i in range(1, 13)})

DEFAULT_SETTINGS = {"modifier": "Alt", "key": "F8"}


def _app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


SETTINGS_FILE = _app_dir() / "settings.json"


def load_settings() -> dict:
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
        if data.get("modifier") in MODIFIERS and data.get("key") in KEYS:
            return data
    except (OSError, ValueError):
        pass
    return dict(DEFAULT_SETTINGS)


def save_settings(settings: dict) -> None:
    SETTINGS_FILE.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def build_combo(settings: dict) -> str:
    """Например: {'modifier': 'Alt', 'key': 'F8'} -> '<alt>+<f8>'."""
    return f"{MODIFIERS[settings['modifier']]}+{KEYS[settings['key']]}"


def describe(settings: dict) -> str:
    return f"{settings['modifier']} + {settings['key']}"