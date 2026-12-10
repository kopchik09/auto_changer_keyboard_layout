import threading
import time
import uuid

import pyperclip
from pynput import keyboard
from pynput.keyboard import Key, KeyCode

from src.config.settings import load_settings
from src.core.caps import toggle_case
from src.core.layout import convert
from src.system.hotkeys import wait_for_modifiers_released

_kb = keyboard.Controller()

_VK_C = 0x43  # виртуальный код клавиши C, не зависит от раскладки
_VK_V = 0x56  # виртуальный код клавиши V

_POLL_INTERVAL = 0.01  # как часто проверять буфер, в секундах
_COPY_TIMEOUT = 1.5  # большой текст может копироваться дольше полсекунды
_PASTE_BASE_PAUSE = 0.1  # минимальная пауза после Ctrl+V
_KEY_DELAY = 0.02  # пауза между нажатиями, чтобы приложение их увидело

# Одна операция с буфером за раз: быстрые повторные нажатия не должны мешать друг другу
_clipboard_lock = threading.Lock()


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


def transform_selection(transform):
    """Копирует выделение, применяет transform к тексту и вставляет результат обратно."""
    with _clipboard_lock:
        wait_for_modifiers_released()

        old_clipboard = pyperclip.paste()
        marker = uuid.uuid4().hex
        pyperclip.copy(marker)

        _send_ctrl_shortcut(_VK_C)
        text = _wait_for_clipboard_change(marker, _COPY_TIMEOUT)

        if text:
            converted = transform(text)
            if converted != text:
                pyperclip.copy(converted)
                _send_ctrl_shortcut(_VK_V)
                time.sleep(_paste_pause(len(converted)))

        pyperclip.copy(old_clipboard)


def convert_selection():
    transform_selection(convert)


def caps_selection():
    """Переключает регистр: CAPS снимается, или текст переводится в CAPS."""
    # Настройку читаем в момент нажатия, поэтому изменения применяются сразу
    spelling = load_settings()["spelling"]
    transform_selection(lambda text: toggle_case(text, spelling))


def _in_background(action):
    threading.Thread(target=action, daemon=True).start()


def on_layout_hotkey():
    _in_background(convert_selection)


def on_caps_hotkey():
    _in_background(caps_selection)
