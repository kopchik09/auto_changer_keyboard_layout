import threading
import time

import pyperclip
import pystray
from PIL import Image, ImageDraw
from pynput import keyboard

# Клавиши на одних и тех же физических местах: английская и русская раскладки
EN = "qwertyuiop[]asdfghjkl;'zxcvbnm,./"
RU = "йцукенгшщзхъфывапролджэячсмитьбю."

EN_TO_RU = {}
RU_TO_EN = {}
for e, r in zip(EN + EN.upper(), RU + RU.upper()):
    EN_TO_RU[ord(e)] = r
    RU_TO_EN[ord(r)] = e
EN_TO_RU_TABLE = str.maketrans(EN_TO_RU)  # уже словарь кодов
RU_TO_EN_TABLE = RU_TO_EN


def convert(text: str) -> str:
    """Определяет, в какую сторону переводить, и переводит."""
    en_count = sum(1 for c in text if c.lower() in EN)
    ru_count = sum(1 for c in text if c.lower() in RU)
    if en_count >= ru_count:
        return text.translate(EN_TO_RU)
    return text.translate(RU_TO_EN)


kb = keyboard.Controller()


def send_ctrl(key: str):
    with kb.pressed(keyboard.Key.ctrl):
        kb.press(key)
        kb.release(key)


def convert_selection():
    old_clipboard = pyperclip.paste()
    pyperclip.copy("")          # чтобы понять, скопировалось ли что-то
    send_ctrl("c")
    time.sleep(0.15)

    text = pyperclip.paste()
    if text:
        pyperclip.copy(convert(text))
        time.sleep(0.05)
        send_ctrl("v")
        time.sleep(0.3)

    pyperclip.copy(old_clipboard)  # возвращаем то, что было в буфере


def on_hotkey():
    # Запускаем в отдельном потоке, чтобы не тормозить слушатель клавиш
    threading.Thread(target=convert_selection, daemon=True).start()


def make_icon_image():
    img = Image.new("RGB", (64, 64), "darkblue")
    ImageDraw.Draw(img).text((18, 18), "RU", fill="white")
    return img


listener = keyboard.GlobalHotKeys({"<f8>": on_hotkey})
listener.start()

icon = pystray.Icon(
    "layout_fixer",
    make_icon_image(),
    "Смена раскладки (F8)",
    menu=pystray.Menu(
        pystray.MenuItem(
            "Выход",
            lambda icon, item: (listener.stop(), icon.stop()),
        ),
    ),
)
icon.run()


