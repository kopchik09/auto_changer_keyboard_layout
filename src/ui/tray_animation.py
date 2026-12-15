import math
import threading
import traceback

from PIL import Image, ImageDraw

FRAME_DELAY = 0.05  # секунды между кадрами
FRAME_COUNT = 60  # кадров на один цикл синий → фиолетовый → синий

BLUE = (30, 60, 160)
PURPLE = (120, 50, 200)


def _mix(a: tuple, b: tuple, t: float) -> tuple:
    """Смешивает два цвета: t=0 даёт a, t=1 даёт b."""
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _make_frame(color: tuple) -> Image.Image:
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((0, 0, 63, 63), radius=14, fill=color + (255,))
    draw.text((18, 18), "RU", fill="white")
    return img


def make_frames() -> list[Image.Image]:
    """Готовит все кадры заранее, чтобы во время работы только переключать картинки."""
    frames = []
    for i in range(FRAME_COUNT):
        t = (1 - math.cos(2 * math.pi * i / FRAME_COUNT)) / 2
        frames.append(_make_frame(_mix(BLUE, PURPLE, t)))
    return frames


class TrayAnimator:
    """Меняет картинку иконки в отдельном потоке. Можно запускать и останавливать сколько угодно раз."""

    def __init__(self, icon, frames: list[Image.Image], delay: float = FRAME_DELAY):
        self._icon = icon
        self._frames = frames
        self._delay = delay
        self._lock = threading.Lock()
        self._thread = None
        self._stop_event = None

    @property
    def running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def start(self):
        with self._lock:
            if self.running:
                return
            self._stop_event = threading.Event()
            self._thread = threading.Thread(
                target=self._run, args=(self._stop_event,), daemon=True
            )
            self._thread.start()

    def stop(self):
        with self._lock:
            thread, event = self._thread, self._stop_event
            self._thread = None
            self._stop_event = None

        if event is not None:
            event.set()
        if thread is not None and thread is not threading.current_thread():
            thread.join(timeout=1)

        # Возвращаем статичный синий кадр, чтобы иконка не застряла на произвольном цвете
        self._icon.icon = self._frames[0]

    def _run(self, stop_event: threading.Event):
        try:
            step = 0
            while not stop_event.is_set():
                self._icon.icon = self._frames[step % len(self._frames)]
                step += 1
                stop_event.wait(self._delay)
        except Exception:
            traceback.print_exc()


_animator = None


def attach_animator(animator: TrayAnimator):
    """Регистрирует анимацию, чтобы окно настроек могло её включить или выключить."""
    global _animator
    _animator = animator


def set_animation_enabled(enabled: bool):
    if _animator is None:
        return
    if enabled:
        _animator.start()
    else:
        _animator.stop()
