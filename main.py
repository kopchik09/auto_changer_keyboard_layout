from src.clipboard_actions import on_hotkey
from src.hotkeys import hotkeys, start_key_tracker
from src.settings import build_combo, load_settings
from src.tray import create_tray_icon


def main():
    hotkeys.set_callback(on_hotkey)
    start_key_tracker()
    hotkeys.start(build_combo(load_settings()))

    icon = create_tray_icon()
    icon.run()


if __name__ == "__main__":
    main()
