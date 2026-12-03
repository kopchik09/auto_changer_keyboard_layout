import pystray
from PIL import Image, ImageDraw

from src.hotkeys import hotkeys, stop_key_tracker
from src.settings_window import open_settings_window


def _make_icon_image():
    img = Image.new("RGB", (64, 64), "darkblue")
    ImageDraw.Draw(img).text((18, 18), "RU", fill="white")
    return img


def _quit(icon, item):
    hotkeys.stop()
    stop_key_tracker()
    icon.stop()


def create_tray_icon() -> pystray.Icon:
    return pystray.Icon(
        "layout_fixer",
        _make_icon_image(),
        "Смена раскладки",
        menu=pystray.Menu(
            pystray.MenuItem("Настройки", open_settings_window),
            pystray.MenuItem("Выход", _quit),
        ),
    )
