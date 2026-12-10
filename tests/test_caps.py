import pytest

from src.core.caps import to_lower, to_sentence_case, to_upper, toggle_case


def test_to_upper():
    assert to_upper("привет, world") == "ПРИВЕТ, WORLD"


def test_to_lower():
    assert to_lower("ПРИВЕТ, WORLD") == "привет, world"


@pytest.mark.parametrize(
    "source, expected",
    [
        ("ПРИВЕТ КАК ДЕЛА", "Привет как дела"),
        ("ПРИВЕТ. КАК ДЕЛА? ОТЛИЧНО! ДА", "Привет. Как дела? Отлично! Да"),
        ("ПЕРВОЕ... ВТОРОЕ", "Первое... Второе"),
        ("ПЕРВАЯ СТРОКА\nВТОРАЯ СТРОКА", "Первая строка\nВторая строка"),
        ("ДА\n\n  НЕТ", "Да\n\n  Нет"),
        ("ПРИВЕТ. «КАК ДЕЛА»", "Привет. «Как дела»"),
        ("ПРИВЕТ, КАК ДЕЛА", "Привет, как дела"),
        ("ЁЖИК. ЁЛКА", "Ёжик. Ёлка"),
        ("hELLO wORLD. ok", "Hello world. Ok"),
        ("- ПУНКТ ОДИН\n- ПУНКТ ДВА", "- Пункт один\n- Пункт два"),
        ("", ""),
    ],
)
def test_sentence_case(source, expected):
    assert to_sentence_case(source) == expected


# ---------- Переключение CAPS ----------


def test_toggle_makes_upper_when_text_has_lowercase():
    assert toggle_case("Привет, мир", spelling=True) == "ПРИВЕТ, МИР"


def test_toggle_makes_upper_for_mixed_text_regardless_of_spelling():
    assert toggle_case("Привет. Как дела", spelling=False) == "ПРИВЕТ. КАК ДЕЛА"


def test_toggle_removes_caps_with_spelling():
    assert toggle_case("ПРИВЕТ. КАК ДЕЛА", spelling=True) == "Привет. Как дела"


def test_toggle_removes_caps_without_spelling():
    assert toggle_case("ПРИВЕТ. КАК ДЕЛА", spelling=False) == "привет. как дела"


def test_toggle_round_trip_returns_to_sentence_case():
    text = "Привет. Как дела"
    once = toggle_case(text, spelling=True)
    assert once == "ПРИВЕТ. КАК ДЕЛА"
    assert toggle_case(once, spelling=True) == "Привет. Как дела"


def test_toggle_leaves_text_without_letters_unchanged():
    assert toggle_case("123 ... !!!", spelling=True) == "123 ... !!!"
