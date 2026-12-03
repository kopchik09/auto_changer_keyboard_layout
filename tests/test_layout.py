import pytest

from src.layout import EN, RU, convert

# ---------- Базовая конвертация ----------


@pytest.mark.parametrize(
    "source, expected",
    [
        ("ghbdtn", "привет"),
        ("rfr ltkf", "как дела"),
        ("ghbdtn vbh", "привет мир"),
    ],
)
def test_en_to_ru(source, expected):
    assert convert(source) == expected


@pytest.mark.parametrize(
    "source, expected",
    [
        ("руддщ", "hello"),
        ("как дела", "rfr ltkf"),
        ("привет мир", "ghbdtn vbh"),
    ],
)
def test_ru_to_en(source, expected):
    assert convert(source) == expected


# ---------- Регистр ----------


@pytest.mark.parametrize(
    "source, expected",
    [
        ("Ghbdtn", "Привет"),
        ("GHBDTN", "ПРИВЕТ"),
        ("Hello", "Руддщ"),
        ("Привет", "Ghbdtn"),
        ("ПРИВЕТ", "GHBDTN"),
    ],
)
def test_keeps_case(source, expected):
    assert convert(source) == expected


# ---------- Цифры, пробелы и текст без букв ----------


@pytest.mark.parametrize(
    "source, expected",
    [
        ("ghbdtn 2024", "привет 2024"),
        ("  ghbdtn  ", "  привет  "),
        ("ghbdtn\nghbdtn", "привет\nпривет"),
    ],
)
def test_keeps_digits_and_whitespace(source, expected):
    assert convert(source) == expected


@pytest.mark.parametrize("source", ["", "   ", "123", "\t\n"])
def test_text_without_letters_is_unchanged(source):
    assert convert(source) == source


# ---------- Выбор направления ----------


def test_direction_follows_majority_of_russian_letters():
    # Русских букв больше, поэтому переводим в английскую раскладку.
    # Латиница "hi" не относится к русским буквам и остаётся как есть.
    assert convert("привет hi") == "ghbdtn hi"


def test_direction_follows_majority_of_english_letters():
    assert convert("ghbdtn пр") == "привет пр"


# ---------- Обратимость ----------


@pytest.mark.parametrize(
    "sample",
    [
        "ghbdtn",
        "Hello World",
        "привет мир",
        "Как дела",
    ],
)
def test_double_conversion_returns_original(sample):
    assert convert(convert(sample)) == sample


# ---------- Соответствие клавиш ----------


def test_each_letter_maps_to_its_pair():
    # Берём только буквы: знаки препинания в таблице ведут себя по-другому
    # (например, "/" в английской раскладке совпадает с "." в русской)
    for en_char, ru_char in zip(EN, RU):
        if en_char.isalpha():
            assert convert(en_char) == ru_char
            assert convert(ru_char) == en_char
