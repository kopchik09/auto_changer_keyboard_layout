from src.config.settings import build_combos, load_settings
from src.system.clipboard_actions import on_caps_hotkey, on_layout_hotkey
from src.system.hotkeys import hotkeys, start_key_tracker
from src.ui.tray import run_tray


def main():
    hotkeys.register("layout", on_layout_hotkey)
    hotkeys.register("caps", on_caps_hotkey)
    start_key_tracker()
    hotkeys.apply(build_combos(load_settings()))
    run_tray()


if __name__ == "__main__":
    main()
