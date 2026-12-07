import re
from functools import lru_cache

# Каждый символ английской строки стоит на той же клавише, что и символ русской.
EN_KEYS = (
    "qwertyuiop[]asdfghjkl;'zxcvbnm,./" + 'QWERTYUIOP{}ASDFGHJKL:"ZXCVBNM<>?' + "`~"
)
RU_KEYS = (
    "йцукенгшщзхъфывапролджэячсмитьбю." + "ЙЦУКЕНГШЩЗХЪФЫВАПРОЛДЖЭЯЧСМИТЬБЮ," + "ёЁ"
)

EN_TO_RU = str.maketrans(EN_KEYS, RU_KEYS)
RU_TO_EN = str.maketrans(RU_KEYS, EN_KEYS)

_EN_LETTERS = frozenset("qwertyuiopasdfghjklzxcvbnm")
_RU_LETTERS = frozenset("йцукенгшщзхъфывапролджэячсмитьбюё")

# Кавычки всегда считаются пунктуацией, даже если совпадают с э или Э.
_QUOTES = "\"'«»„“”"
# Знаки в конце слова считаются пунктуацией. В начале слова ; , . могут быть буквами ж, б, ю.
_TRAILING = ".,;:!?"

_WORD = re.compile(r"\S+")
# Делит слово на: начальные кавычки, середину и конечную пунктуацию
_EDGES = re.compile(
    rf"^([{re.escape(_QUOTES)}]*)(.*?)([{re.escape(_QUOTES + _TRAILING)}]*)$"
)


@lru_cache(maxsize=100_000)
def _convert_word(word: str) -> str:
    lead, core, tail = _EDGES.match(word).groups()

    en = sum(1 for c in core if c.lower() in _EN_LETTERS)
    ru = sum(1 for c in core if c.lower() in _RU_LETTERS)
    if en == 0 and ru == 0:
        return word

    table = EN_TO_RU if en >= ru else RU_TO_EN
    return lead + core.translate(table) + tail


def convert(text: str) -> str:
    """Переводит каждое слово в другую раскладку. Пробелы, переносы и кавычки по краям сохраняются."""
    return _WORD.sub(lambda m: _convert_word(m.group()), text)
