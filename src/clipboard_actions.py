import threading
import time
import uuid

import pyperclip
from pynput import keyboard

from src.hotkeys import wait_for_modifiers_released
from src.layout import convert

_kb = keyboard.Controller()

_POLL_INTERVAL = 0.01   # как часто проверять буфер, в секундах
_COPY_TIMEOUT = 0.5     # сколько ждать копирования, если ничего не выделено
_PASTE_PAUSE = 0.1      # пауза после вставки, чтобы приложение успело прочитать буфер


def _send_ctrl(key: str):
    with _kb.pressed(keyboard.Key.ctrl):
        _kb.press(key)
        _kb.release(key)


def _wait_for_clipboard_change(marker: str, timeout: float):
    """Ждёт, пока в буфере появится значение, отличное от marker. Возвращает None по таймауту."""
    end = time.time() + timeout
    while time.time() < end:
        text = pyperclip.paste()
        if text != marker:
            return text
        time.sleep(_POLL_INTERVAL)
    return None


def convert_selection():
    wait_for_modifiers_released()

    old_clipboard = pyperclip.paste()
    marker = uuid.uuid4().hex          # уникальная метка, которую не спутать с текстом
    pyperclip.copy(marker)

    _send_ctrl("c")
    text = _wait_for_clipboard_change(marker, _COPY_TIMEOUT)

    if text:
        pyperclip.copy(convert(text))
        _send_ctrl("v")
        time.sleep(_PASTE_PAUSE)

    pyperclip.copy(old_clipboard)


def on_hotkey():
    threading.Thread(target=convert_selection, daemon=True).start()