import threading
import tkinter as tk
from tkinter import messagebox, ttk

from src.config.settings import (
    HOTKEY_NAMES,
    KEYS,
    MODIFIERS,
    build_combos,
    describe,
    load_settings,
    save_settings,
)
from src.system.hotkeys import hotkeys
from src.ui.tray_animation import set_animation_enabled

_window_open = False


def _validate(new_settings: dict) -> str | None:
    """Возвращает текст ошибки или None, если всё в порядке."""
    seen = {}
    for name, hk in new_settings["hotkeys"].items():
        if hk["modifier"] not in MODIFIERS or hk["key"] not in KEYS:
            return "Выбери обе клавиши для каждого действия."
        pair = (hk["modifier"], hk["key"])
        if pair in seen:
            return (
                f"Одна комбинация назначена дважды: "
                f"«{HOTKEY_NAMES[seen[pair]]}» и «{HOTKEY_NAMES[name]}»."
            )
        seen[pair] = name
    return None


def _add_hotkey_row(parent, row: int, label: str, mod_var, key_var, on_change):
    ttk.Label(parent, text=label).grid(
        row=row, column=0, sticky="w", pady=4, padx=(0, 10)
    )
    box = ttk.Frame(parent)
    box.grid(row=row, column=1, sticky="w")

    mod_box = ttk.Combobox(
        box, textvariable=mod_var, values=list(MODIFIERS), state="readonly", width=8
    )
    mod_box.pack(side="left")
    ttk.Label(box, text=" + ").pack(side="left")
    key_box = ttk.Combobox(
        box, textvariable=key_var, values=list(KEYS), state="readonly", width=8
    )
    key_box.pack(side="left")

    # Событие срабатывает только при выборе пользователем, а не при программной смене значения
    mod_box.bind("<<ComboboxSelected>>", on_change)
    key_box.bind("<<ComboboxSelected>>", on_change)


def _run_window():
    global _window_open
    _window_open = True

    saved = {"settings": load_settings()}  # последнее успешно сохранённое состояние
    current = saved["settings"]

    root = tk.Tk()
    root.title("Настройки")
    root.resizable(False, False)

    hk_vars = {
        name: (tk.StringVar(value=hk["modifier"]), tk.StringVar(value=hk["key"]))
        for name, hk in current["hotkeys"].items()
    }
    anim_var = tk.BooleanVar(value=current["animation"])
    spelling_var = tk.BooleanVar(value=current["spelling"])

    def read_form() -> dict:
        return {
            "animation": anim_var.get(),
            "spelling": spelling_var.get(),
            "hotkeys": {
                name: {"modifier": m.get(), "key": k.get()}
                for name, (m, k) in hk_vars.items()
            },
        }

    def show_saved(settings: dict):
        """Возвращает поля к последним сохранённым значениям, например после ошибки."""
        for name, (m, k) in hk_vars.items():
            m.set(settings["hotkeys"][name]["modifier"])
            k.set(settings["hotkeys"][name]["key"])
        anim_var.set(settings["animation"])
        spelling_var.set(settings["spelling"])

    def apply_changes(*_):
        """Вызывается при любом изменении. Проверяет, применяет и сохраняет настройки."""
        new_settings = read_form()

        error = _validate(new_settings)
        if error:
            messagebox.showerror("Ошибка", error, parent=root)
            show_saved(saved["settings"])
            return

        try:
            hotkeys.apply(build_combos(new_settings))
        except Exception as exc:
            messagebox.showerror(
                "Ошибка", f"Не удалось назначить клавиши:\n{exc}", parent=root
            )
            show_saved(saved["settings"])
            return

        save_settings(new_settings)
        set_animation_enabled(new_settings["animation"])
        saved["settings"] = new_settings
        status.config(text="Сохранено автоматически")

    frame = ttk.Frame(root, padding=15)
    frame.pack()

    _add_hotkey_row(frame, 0, "Смена раскладки:", *hk_vars["layout"], apply_changes)
    _add_hotkey_row(frame, 1, "Смена CAPS:", *hk_vars["caps"], apply_changes)

    ttk.Checkbutton(
        frame, text="Анимация иконки в трее", variable=anim_var, command=apply_changes
    ).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)

    status = ttk.Label(frame, text="Изменения сохраняются сразу")
    status.grid(row=3, column=0, columnspan=2, pady=8)

    advanced = {"window": None}

    def open_advanced():
        existing = advanced["window"]
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return

        win = tk.Toplevel(root)
        win.title("Дополнительные настройки")
        win.resizable(False, False)
        advanced["window"] = win

        def close_advanced():
            advanced["window"] = None
            win.destroy()

        win.protocol("WM_DELETE_WINDOW", close_advanced)

        adv = ttk.Frame(win, padding=15)
        adv.pack()

        ttk.Checkbutton(
            adv,
            text="Соблюдать орфографию при смене CAPS",
            variable=spelling_var,
            command=apply_changes,
        ).grid(row=0, column=0, sticky="w")

        ttk.Label(
            adv,
            justify="left",
            wraplength=380,
            text=(
                "Включено: первая буква предложения и буква после . ! ? остаются заглавными, "
                "остальной текст строчный.\n"
                "Выключено: весь текст в нижнем регистре."
            ),
        ).grid(row=1, column=0, sticky="w", pady=(8, 12))

        ttk.Button(adv, text="Закрыть", command=close_advanced).grid(
            row=2, column=0, sticky="e"
        )

    buttons = ttk.Frame(frame)
    buttons.grid(row=4, column=0, columnspan=2)
    ttk.Button(buttons, text="Дополнительно...", command=open_advanced).pack()

    def close():
        global _window_open
        _window_open = False
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    root.mainloop()
    _window_open = False


def open_settings_window(icon=None, item=None):
    if _window_open:
        return
    threading.Thread(target=_run_window, daemon=True).start()
