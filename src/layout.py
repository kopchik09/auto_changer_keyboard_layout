EN = "qwertyuiop[]asdfghjkl;'zxcvbnm,./"
RU = "йцукенгшщзхъфывапролджэячсмитьбю."

EN_TO_RU = {}
RU_TO_EN = {}
for _e, _r in zip(EN + EN.upper(), RU + RU.upper()):
    EN_TO_RU[ord(_e)] = _r
    RU_TO_EN[ord(_r)] = _e


def convert(text: str) -> str:
    """Переводит текст в другую раскладку, определяя направление по преобладающим буквам."""
    en_count = sum(1 for c in text if c.lower() in EN)
    ru_count = sum(1 for c in text if c.lower() in RU)
    if en_count >= ru_count:
        return text.translate(EN_TO_RU)
    return text.translate(RU_TO_EN)
