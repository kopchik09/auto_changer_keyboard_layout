import copy
import json
import sys
from pathlib import Path

MODIFIERS = {"Ctrl": "<ctrl>", "Alt": "<alt>", "Shift": "<shift>"}

KEYS = {letter: letter for letter in "abcdefghijklmnopqrstuvwxyz"}
KEYS.update({f"F{i}": f"<f{i}>" for i in range(1, 13)})

HOTKEY_NAMES = {
    "layout": "Смена раскладки",
    "caps": "Смена CAPS",
}

DEFAULT_SETTINGS = {
    "animation": True,
    "spelling": True,
    "hotkeys": {
        "layout": {"modifier": "Alt", "key": "F8"},
        "caps": {"modifier": "Alt", "key": "F9"},
    },
}


def _app_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    # src/config/settings.py -> config -> src -> корень проекта
    return Path(__file__).resolve().parents[2]


SETTINGS_FILE = _app_dir() / "settings.json"


def _valid_hotkey(value, fallback: dict) -> dict:
    if (
        isinstance(value, dict)
        and value.get("modifier") in MODIFIERS
        and value.get("key") in KEYS
    ):
        return {"modifier": value["modifier"], "key": value["key"]}
    return dict(fallback)


def load_settings() -> dict:
    defaults = copy.deepcopy(DEFAULT_SETTINGS)
    try:
        data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return defaults
    if not isinstance(data, dict):
        return defaults

    hotkeys_data = data.get("hotkeys")
    if not isinstance(hotkeys_data, dict):
        hotkeys_data = {}

    # Миграция со старых версий: одна клавиша лежала в корне файла
    if "hotkeys" not in data and "modifier" in data and "key" in data:
        hotkeys_data["layout"] = {"modifier": data["modifier"], "key": data["key"]}

    # Миграция: раньше было два действия (lower и upper), теперь одно переключение (caps)
    if "caps" not in hotkeys_data and "lower" in hotkeys_data:
        hotkeys_data["caps"] = hotkeys_data["lower"]

    return {
        "animation": bool(data.get("animation", defaults["animation"])),
        "spelling": bool(data.get("spelling", defaults["spelling"])),
        "hotkeys": {
            name: _valid_hotkey(hotkeys_data.get(name), fallback)
            for name, fallback in defaults["hotkeys"].items()
        },
    }


def save_settings(settings: dict) -> None:
    SETTINGS_FILE.write_text(
        json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def build_combo(hotkey: dict) -> str:
    """Например: {'modifier': 'Alt', 'key': 'F8'} -> '<alt>+<f8>'."""
    return f"{MODIFIERS[hotkey['modifier']]}+{KEYS[hotkey['key']]}"


def build_combos(settings: dict) -> dict:
    """Возвращает {'layout': '<alt>+<f8>', 'caps': '<alt>+<f9>'}."""
    return {name: build_combo(hk) for name, hk in settings["hotkeys"].items()}


def describe(hotkey: dict) -> str:
    return f"{hotkey['modifier']} + {hotkey['key']}"
