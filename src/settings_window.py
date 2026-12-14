import threading
import tkinter as tk
from tkinter import messagebox, ttk

from src.hotkeys import hotkeys
from src.settings import (
    KEYS,
    MODIFIERS,
    build_combo,
    describe,
    load_settings,
    save_settings,
)

_window_open = False


def _run_window():
    global _window_open
    _window_open = True

    current = load_settings()

    root = tk.Tk()
    root.title("Настройки горячей клавиши")
    root.resizable(False, False)

    mod_var = tk.StringVar(value=current["modifier"])
    key_var = tk.StringVar(value=current["key"])

    frame = ttk.Frame(root, padding=15)
    frame.pack()

    ttk.Label(frame, text="Первая клавиша:").grid(row=0, column=0, sticky="w", pady=5)
    ttk.Combobox(
        frame, textvariable=mod_var, values=list(MODIFIERS), state="readonly", width=12
    ).grid(row=0, column=1, padx=10)

    ttk.Label(frame, text="Вторая клавиша:").grid(row=1, column=0, sticky="w", pady=5)
    ttk.Combobox(
        frame, textvariable=key_var, values=list(KEYS), state="readonly", width=12
    ).grid(row=1, column=1, padx=10)

    status = ttk.Label(frame, text=f"Сейчас: {describe(current)}")
    status.grid(row=2, column=0, columnspan=2, pady=10)

    def save():
        new_settings = {"modifier": mod_var.get(), "key": key_var.get()}
        if new_settings["modifier"] not in MODIFIERS or new_settings["key"] not in KEYS:
            messagebox.showerror("Ошибка", "Выбери обе клавиши.", parent=root)
            return
        try:
            hotkeys.start(build_combo(new_settings))
        except Exception as exc:
            messagebox.showerror(
                "Ошибка", f"Не удалось назначить клавишу:\n{exc}", parent=root
            )
            return
        save_settings(new_settings)
        status.config(text=f"Сохранено: {describe(new_settings)}")

    ttk.Button(frame, text="Сохранить", command=save).grid(
        row=3, column=0, columnspan=2
    )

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
