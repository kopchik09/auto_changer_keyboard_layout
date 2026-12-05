import re

# Каждый символ английской строки стоит на той же клавише, что и символ русской.
# Порядок: нижний регистр, затем Shift, затем клавиша «ё».
EN_KEYS = "qwertyuiop[]asdfghjkl;'zxcvbnm,./" + 'QWERTYUIOP{}ASDFGHJKL:"ZXCVBNM<>?' + "`~"
RU_KEYS = "йцукенгшщзхъфывапролджэячсмитьбю." + "ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ," + "ёЁ"

EN_TO_RU = str.maketrans(EN_KEYS, RU_KEYS)
RU_TO_EN = str.maketrans(RU_KEYS, EN_KEYS)

# Только буквы, без знаков. По ним определяем направление.
_EN_LETTERS = set("qwertyuiopasdfghjklzxcvbnm")
_RU_LETTERS = set("йцукенгшщзхъфывапролджэячсмитьбюё")

# Слово - это любая последовательность непробельных символов
_WORD = re.compile(r"\S+")


def _table_for(word: str):
    """Возвращает таблицу перевода для слова или None, если в слове нет букв."""
    en = sum(1 for c in word if c.lower() in _EN_LETTERS)
    ru = sum(1 for c in word if c.lower() in _RU_LETTERS)
    if en == 0 and ru == 0:
        return None
    return EN_TO_RU if en >= ru else RU_TO_EN


def _fix_word(match: re.Match) -> str:
    word = match.group()
    table = _table_for(word)
    return word if table is None else word.translate(table)


def convert(text: str) -> str:
    """Переводит каждое слово в другую раскладку. Пробелы и переносы строк сохраняются."""
    return _WORD.sub(_fix_word, text)