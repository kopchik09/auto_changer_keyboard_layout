import threading
import time

import pyperclip
from pynput import keyboard

from src.hotkeys import wait_for_modifiers_released
from src.layout import convert

_kb = keyboard.Controller()


def _send_ctrl(key: str):
    with _kb.pressed(keyboard.Key.ctrl):
        _kb.press(key)
        _kb.release(key)


def convert_selection():
    wait_for_modifiers_released()
    time.sleep(0.05)

    old_clipboard = pyperclip.paste()
    pyperclip.copy("")
    _send_ctrl("c")
    time.sleep(0.15)

    text = pyperclip.paste()
    if text:
        pyperclip.copy(convert(text))
        time.sleep(0.05)
        _send_ctrl("v")
        time.sleep(0.3)

    pyperclip.copy(old_clipboard)


def on_hotkey():
    threading.Thread(target=convert_selection, daemon=True).start()
