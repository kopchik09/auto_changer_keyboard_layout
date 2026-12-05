import pytest

from src.layout import convert


# ---------- Базовая конвертация ----------

@pytest.mark.parametrize("source, expected", [
    ("ghbdtn", "привет"),
    ("rfr ltkf", "как дела"),
    ("ghbdtn vbh", "привет мир"),
])
def test_en_to_ru(source, expected):
    assert convert(source) == expected


@pytest.mark.parametrize("source, expected", [
    ("руддщ", "hello"),
    ("как дела", "rfr ltkf"),
    ("привет мир", "ghbdtn vbh"),
])
def test_ru_to_en(source, expected):
    assert convert(source) == expected


# ---------- Регистр ----------

@pytest.mark.parametrize("source, expected", [
    ("Ghbdtn", "Привет"),
    ("GHBDTN", "ПРИВЕТ"),
    ("Hello", "Руддщ"),
    ("Привет", "Ghbdtn"),
    ("ПРИВЕТ", "GHBDTN"),
])
def test_keeps_case(source, expected):
    assert convert(source) == expected


# ---------- Символы на клавишах ----------

# Пары: символ английской раскладки и символ русской на той же клавише
SYMBOL_PAIRS = [
    ("[", "х"), ("]", "ъ"), (";", "ж"), ("'", "э"), (",", "б"), (".", "ю"), ("/", "."),
    ("{", "Х"), ("}", "Ъ"), (":", "Ж"), ('"', "Э"), ("<", "Б"), (">", "Ю"), ("?", ","),
    ("`", "ё"), ("~", "Ё"),
]


@pytest.mark.parametrize("en_char, ru_char", SYMBOL_PAIRS)
def test_symbol_inside_word_is_converted(en_char, ru_char):
    # Буквы рядом нужны, чтобы символ был частью слова
    assert convert("q" + en_char) == "й" + ru_char
    assert convert("Q" + en_char) == "Й" + ru_char


@pytest.mark.parametrize("en_char, ru_char", SYMBOL_PAIRS)
def test_symbol_inside_russian_word_is_converted_back(en_char, ru_char):
    assert convert("й" + ru_char) == "q" + en_char


def test_mistyped_word_with_brackets():
    # "[jhjij" набрано в английской раскладке вместо "хорошо"
    assert convert("[jhjij") == "хорошо"


def test_sentence_period_after_word():
    assert convert("ghbdtn/") == "привет."


# ---------- Текст без букв ----------

@pytest.mark.parametrize("source", ["", "   ", "123", "...", "\t\n", "- -"])
def test_text_without_letters_is_unchanged(source):
    assert convert(source) == source


def test_digits_and_whitespace_are_kept():
    assert convert("ghbdtn 2024") == "привет 2024"
    assert convert("  ghbdtn  ") == "  привет  "
    assert convert("ghbdtn\nghbdtn") == "привет\nпривет"


# ---------- Направление для каждого слова ----------

def test_each_word_gets_its_own_direction():
    assert convert("ghbdtn руддщ") == "привет hello"


# ---------- Большой текст ----------

def test_large_text_is_converted_line_by_line():
    source = "ghbdtn vbh rfr ltkf\n" * 5000
    expected = "привет мир как дела\n" * 5000
    assert convert(source) == expected


# ---------- Обратимость ----------

@pytest.mark.parametrize("sample", [
    "ghbdtn",
    "Hello, World",
    "{World}",
    "привет мир",
    "Как дела",
])
def test_double_conversion_returns_original(sample):
    assert convert(convert(sample)) == sample