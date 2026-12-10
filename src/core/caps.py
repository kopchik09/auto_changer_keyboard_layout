import re

# Начало предложения: начало текста, конец предложения (. ! ? …) или начало строки.
# Группа 2 пропускает пробелы, кавычки, скобки и тире перед первой буквой.
_SENTENCE_START = re.compile(r'(^|[.!?…]\s+|\n\s*)([\s«"“„(\[—\-–•*]*)([^\W\d_])')


def to_upper(text: str) -> str:
    return text.upper()


def to_lower(text: str) -> str:
    return text.lower()


def to_sentence_case(text: str) -> str:
    """Весь текст строчными, кроме первой буквы предложения и буквы после . ! ? … или переноса строки."""
    lowered = text.lower()
    return _SENTENCE_START.sub(
        lambda m: m.group(1) + m.group(2) + m.group(3).upper(), lowered
    )


def has_lowercase(text: str) -> bool:
    return any(c.islower() for c in text)


def toggle_case(text: str, spelling: bool) -> str:
    """
    Если в тексте есть строчные буквы, делает CAPS.
    Если строчных нет, убирает CAPS: с орфографией или без неё.
    """
    if has_lowercase(text):
        return to_upper(text)
    return to_sentence_case(text) if spelling else to_lower(text)
