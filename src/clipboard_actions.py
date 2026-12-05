import threading
import time
import uuid

import pyperclip
from pynput import keyboard

from src.hotkeys import wait_for_modifiers_released
from src.layout import convert

_kb = keyboard.Controller()

_POLL_INTERVAL = 0.01  # как часто проверять буфер, в секундах
_COPY_TIMEOUT = 1.5  # большой текст может копироваться дольше полсекунды
_PASTE_BASE_PAUSE = 0.1  # минимальная пауза после Ctrl+V


def _send_ctrl(key: str):
    with _kb.pressed(keyboard.Key.ctrl):
        _kb.press(key)
        _kb.release(key)


def _paste_pause(text_length: int) -> float:
    """Добавляет по 0,1 секунды на каждые 10 000 символов, чтобы приложение успело вставить текст."""
    return _PASTE_BASE_PAUSE + text_length / 100_000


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
    marker = uuid.uuid4().hex
    pyperclip.copy(marker)

    _send_ctrl("c")
    text = _wait_for_clipboard_change(marker, _COPY_TIMEOUT)

    if text:
        converted = convert(text)
        pyperclip.copy(converted)
        _send_ctrl("v")
        time.sleep(_paste_pause(len(converted)))

    pyperclip.copy(old_clipboard)


def on_hotkey():
    threading.Thread(target=convert_selection, daemon=True).start()
