"""Synonyms, diminutives and stop words for matching prompt elements in a story.

    from checker.lexicon import variants, same_word, content_words
    variants("zec")                 # -> {"zec", "zeko", "zečić", "zeka", ...}
    same_word("lisic", "lisicom")   # -> True (prefix match on stems)
    content_words("dvorište bakine kuće")  # -> ["dvorište", "bakine", "kuće"]

SYNONYMS groups words that count as the same character (annotation guidelines, section 1:
inflected forms, diminutives and synonyms all count). Keys and values are lemmas / base forms;
forms with fleeting "a" (pas -> psa) are listed explicitly because the stem fallback can't
derive them. Extend the groups when new characters appear in prompts.jsonl.
"""

import re

SYNONYMS: list[set[str]] = [
    {"zec", "zeko", "zeka", "zečić", "zekan", "zečica"},
    {"lisica", "lija", "lisac", "lisičica", "lisičić"},
    {"vuk", "vučić", "vučica", "kurjak"},
    {"medvjed", "medo", "meda", "medvjedić", "mečka", "meče"},
    {"pas", "psa", "psu", "psom", "psi", "pse", "kuca", "kuco", "kuče", "psić", "kučence", "džukela"},
    {"mačka", "mačak", "mače", "maca", "mačkica", "mačić", "cica"},
    {"jež", "ježić", "ježica"},
    {"vjeverica", "vjeveričica"},
    {"miš", "mišić", "miška"},
    {"sova", "sovica", "sovuljaga"},
    {"žaba", "žabica", "žabac", "kreketuša"},
    {"patka", "patak", "pače", "pačić", "patkica"},
    {"guska", "gusak", "gušče", "guščić"},
    {"kokoš", "koka", "kokoška", "kvočka"},
    {"pile", "pilence", "pilić"},
    {"pijetao", "pjetlić", "horoz"},
    {"ovca", "ovčica", "janje", "jagnje", "janješce"},
    {"krava", "kravica", "tele", "telence"},
    {"konj", "konjić", "ždrijebe", "kobila"},
    {"magarac", "magare", "magarčić"},
    {"ptica", "ptičica", "ptić"},
    {"vrana", "gavran", "vranica"},
    {"vrabac", "vrapčić"},
    {"svraka", "svračak"},
    {"kos", "kosić"},
    {"slavuj", "slavujčić"},
    {"roda", "rodica"},
    {"čaplja"},
    {"golub", "golubica", "golupčić"},
    {"orao", "orlić"},
    {"ris", "risić"},
    {"jazavac", "jazavčić"},
    {"kornjača", "kornjačica"},
    {"puž", "pužić"},
    {"mrav", "mravić"},
    {"bubamara", "bubica"},
    {"leptir", "leptirić"},
    {"gusjenica"},
    {"pčela", "pčelica", "pčelinji"},
    {"riba", "ribica"},
    {"djetlić"},
    {"djevojčica", "djevojka", "cura", "curica", "djevojče"},
    {"dječak", "dječačić", "momak", "momčić", "dečko"},
    {"baka", "bakica", "nana", "nena"},
    {"djed", "dedo", "djedica", "dido"},
    {"mama", "majka", "mati", "mamica"},
    {"tata", "otac", "babo", "tatica"},
    {"brat", "braco", "bratić"},
    {"sestra", "seka", "sestrica"},
    {"učiteljica", "učitelj", "nastavnica", "nastavnik", "razrednica", "razrednik"},
    {"učenik", "učenica", "đak"},
    {"drug", "drugarica", "prijatelj", "prijateljica", "jaran", "jaranica"},
    {"komšija", "komšinica", "susjed", "susjeda", "susjetka"},
    {"majstor", "graditelj", "neimar"},
    {"seljak", "seljanin", "zemljoradnik"},
    {"pastir", "čoban", "ovčar"},
    {"ribar", "ribolovac"},
    {"policajac", "milicajac"},
    {"trener"},
    {"sudija", "sudac"},
    {"veterinar", "veterinarka"},
    {"pekar", "pekarica"},
    {"kovač"},
    {"pčelar"},
    {"splavar"},
    {"planinar"},
    {"fotograf"},
    {"sahadžija", "sajdžija", "urar"},
    {"penzioner", "penzionerka", "starac", "starica"},
    {"putnik", "putnica", "stranac"},
    {"kraljević", "princ"},
    {"kapiten", "kapetan"},
    {"unuk", "unuka", "unuče"},
    {"robot", "robotić"},
    {"balon", "balončić"},
    {"lopta", "loptica"},
    {"knjiga", "knjižica"},
    {"sat", "satić"},
    {"slika", "fotografija"},
    {"telefon", "mobitel"},
    {"novčanik"},
    {"jabuka", "jabučica"},
    {"mrkva", "šargarepa"},
    {"zub", "zubić"},
    {"oblak", "oblačić"},
    {"traktor", "traktorić"},
    {"bicikl", "biciklo"},
    {"radio"},
    {"kutija", "kutijica"},
    {"klupko"},
    {"hrast"},
    {"rijeka", "rječica"},
    {"karta", "mapa"},
    {"projekat", "projekt"},
]

_WORD_TO_GROUP: dict[str, set[str]] = {}
for _g in SYNONYMS:
    for _w in _g:
        _WORD_TO_GROUP.setdefault(_w, set()).update(_g)

# function words and generic modifiers that don't identify a character or a place
STOP = {
    "i", "a", "u", "na", "s", "sa", "o", "od", "do", "iz", "za", "po", "pod", "nad", "pred", "kod",
    "kraj", "pored", "iznad", "ispod", "preko", "prema", "kroz", "bez", "uz", "je", "su", "se",
    "pun", "puna", "puno", "mali", "mala", "malo", "veliki", "velika", "stari", "stara", "staro",
    "stariji", "mladi", "mlada", "novi", "nova", "novo", "mudri", "mudra", "najbolji", "crveni",
    "crvena", "brza", "brzi", "izgubljeni", "izgubljeno", "napušteni", "pokvareni", "nepoznati",
    "zajednički", "zidni", "zidna", "plišani", "izblijedjela", "drugi", "drugog", "prvog", "prvi",
    "koji", "koja", "koje", "to", "ta", "taj", "ono", "ona", "on", "kad", "kada", "ne", "nije",
    "te", "ti", "mi", "ga", "ih", "im", "treba", "uvijek", "sve", "svi", "nego", "ko", "što", "šta",
}

MIN_PREFIX = 3
NAME_RE = re.compile(r"^[A-ZČĆĐŠŽ][a-zčćđšž]+$")


def variants(word: str) -> set[str]:
    """All words that count as the same thing as `word` (incl. itself)."""
    w = word.lower()
    return _WORD_TO_GROUP.get(w, {w})


def content_words(phrase: str) -> list[str]:
    return [w for w in re.findall(r"[^\W\d_]+", phrase) if w.lower() not in STOP]


def split_character(phrase: str) -> tuple[list[str], str | None]:
    """'djevojčica Lejla' -> (['djevojčica'], 'Lejla'); 'pas Žućko' -> (['pas'], 'Žućko');
    'mali vuk' -> (['vuk'], None); 'drug iz razreda' -> (['drug', 'razreda'], None)."""
    toks = re.findall(r"[^\W\d_]+", phrase)
    name = next((t for t in toks[1:] if NAME_RE.match(t)), None)
    if name is None and len(toks) == 1 and NAME_RE.match(toks[0]):
        name = toks[0]
    heads = [t for t in toks if t != name and t.lower() not in STOP]
    return heads, name


FLEETING_A_RE = re.compile(r"^(.*[^aeiou])a([^aeiou])$")


def _forms(stem: str) -> set[str]:
    """A stem and its fleeting-a variant: proplanak -> {proplanak, proplank}, pas -> {pas, ps}."""
    out = {stem}
    m = FLEETING_A_RE.match(stem)
    if m:
        out.add(m.group(1) + m.group(2))
    return out


def same_word(stem_a: str, stem_b: str, min_len: int = MIN_PREFIX) -> bool:
    """Prefix match on stems: 'lisic' ~ 'lisicom', 'bak' ~ 'bakine', 'proplanak' ~ 'proplankom'.
    Avoids 'kos' ~ 'kost' by requiring the shorter one to be >= min_len and the longer one to
    not be much longer."""
    for a in _forms(stem_a.lower()):
        for b in _forms(stem_b.lower()):
            if a == b:
                return True
            short, long_ = (a, b) if len(a) <= len(b) else (b, a)
            if len(short) >= min_len and long_.startswith(short) and len(long_) - len(short) <= 3:
                return True
    return False
