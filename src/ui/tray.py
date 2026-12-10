import pystray

from src.config.settings import load_settings
from src.system.hotkeys import hotkeys, stop_key_tracker
from src.ui.settings_window import open_settings_window
from src.ui.tray_animation import TrayAnimator, attach_animator, make_frames


def run_tray():
    frames = make_frames()
    animator = None  # создаётся ниже, после иконки; функции ниже вызываются позже

    def _setup(icon):
        icon.visible = True
        # Запускаем анимацию только если она включена в настройках
        if load_settings()["animation"]:
            animator.start()

    def _quit(icon, item):
        animator.stop()
        hotkeys.stop()
        stop_key_tracker()
        icon.stop()

    icon = pystray.Icon(
        "layout_fixer",
        frames[0],
        "Смена раскладки",
        menu=pystray.Menu(
            pystray.MenuItem("Настройки", open_settings_window),
            pystray.MenuItem("Выход", _quit),
        ),
    )
    animator = TrayAnimator(icon, frames)
    attach_animator(animator)
    icon.run(setup=_setup)
