import threading
import time
import uuid

import pyperclip
from pynput import keyboard
from pynput.keyboard import Key, KeyCode

from src.hotkeys import wait_for_modifiers_released
from src.layout import convert

_kb = keyboard.Controller()

_VK_C = 0x43  # виртуальный код клавиши C, не зависит от раскладки
_VK_V = 0x56  # виртуальный код клавиши V

_POLL_INTERVAL = 0.01  # как часто проверять буфер, в секундах
_COPY_TIMEOUT = 1.5  # большой текст может копироваться дольше полсекунды
_PASTE_BASE_PAUSE = 0.1  # минимальная пауза после Ctrl+V
_KEY_DELAY = 0.02  # пауза между нажатиями, чтобы приложение их увидело


def _send_ctrl_shortcut(vk: int):
    """Отправляет Ctrl+<клавиша> по виртуальному коду, а не по символу."""
    key = KeyCode.from_vk(vk)
    _kb.press(Key.ctrl)
    time.sleep(_KEY_DELAY)
    _kb.press(key)
    _kb.release(key)
    time.sleep(_KEY_DELAY)
    _kb.release(Key.ctrl)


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

    _send_ctrl_shortcut(_VK_C)
    text = _wait_for_clipboard_change(marker, _COPY_TIMEOUT)

    if text:
        converted = convert(text)
        pyperclip.copy(converted)
        _send_ctrl_shortcut(_VK_V)
        time.sleep(_paste_pause(len(converted)))

    pyperclip.copy(old_clipboard)


def on_hotkey():
    threading.Thread(target=convert_selection, daemon=True).start()
