import threading
import time

from pynput import keyboard

MODIFIER_KEYS = {
    keyboard.Key.ctrl,
    keyboard.Key.ctrl_l,
    keyboard.Key.ctrl_r,
    keyboard.Key.alt,
    keyboard.Key.alt_l,
    keyboard.Key.alt_r,
    keyboard.Key.alt_gr,
    keyboard.Key.shift,
    keyboard.Key.shift_l,
    keyboard.Key.shift_r,
}

_pressed_keys = set()


def _on_press(key):
    _pressed_keys.add(key)


def _on_release(key):
    _pressed_keys.discard(key)


_key_tracker = keyboard.Listener(on_press=_on_press, on_release=_on_release)


def start_key_tracker():
    _key_tracker.start()


def stop_key_tracker():
    _key_tracker.stop()


def wait_for_modifiers_released(timeout: float = 1.0):
    end = time.time() + timeout
    while _pressed_keys & MODIFIER_KEYS and time.time() < end:
        time.sleep(0.02)


class HotkeyManager:
    """Держит один слушатель со всеми горячими клавишами и заменяет его целиком."""

    def __init__(self):
        self._listener = None
        self._lock = threading.Lock()
        self._callbacks = {}

    def register(self, name: str, callback):
        """Связывает имя действия (например 'layout') с функцией."""
        self._callbacks[name] = callback

    def apply(self, combos: dict):
        """combos: {'layout': '<alt>+<f8>', ...}. Если создать слушатель не удалось, старые клавиши остаются."""
        with self._lock:
            mapping = {combo: self._callbacks[name] for name, combo in combos.items()}
            new_listener = keyboard.GlobalHotKeys(mapping)
            new_listener.start()
            self._stop_listener()
            self._listener = new_listener

    def _stop_listener(self):
        if self._listener is not None:
            self._listener.stop()
            self._listener = None

    def stop(self):
        with self._lock:
            self._stop_listener()


hotkeys = HotkeyManager()
