"""Serbian Cyrillic -> Latin (gajica) transliteration."""

import re

_MAP = {
    "А": "A", "Б": "B", "В": "V", "Г": "G", "Д": "D", "Ђ": "Đ", "Е": "E", "Ж": "Ž", "З": "Z",
    "И": "I", "Ј": "J", "К": "K", "Л": "L", "Љ": "Lj", "М": "M", "Н": "N", "Њ": "Nj", "О": "O",
    "П": "P", "Р": "R", "С": "S", "Т": "T", "Ћ": "Ć", "У": "U", "Ф": "F", "Х": "H", "Ц": "C",
    "Ч": "Č", "Џ": "Dž", "Ш": "Š",
}
_MAP.update({k.lower(): v.lower() for k, v in _MAP.items()})
_TABLE = str.maketrans(_MAP)


def cyr_to_lat(text: str) -> str:
    text = text.translate(_TABLE)
    # Џ, Љ, Њ inside an ALL-CAPS word should become DŽ, LJ, NJ (HATIDžA -> HATIDŽA)
    return re.sub(r"(?<=[A-ZČĆĐŠŽ])(Dž|Lj|Nj)|(Dž|Lj|Nj)(?=[A-ZČĆĐŠŽ])", lambda m: m.group(0).upper(), text)
