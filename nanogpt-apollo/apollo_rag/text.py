"""Shared text normalization, Serbian/Cyrillic folding, stemming, and placeholder detection."""

import re

SERBIAN_FOLD = str.maketrans({"\u010d": "c", "\u0107": "c", "\u0161": "s", "\u017e": "z", "\u0111": "dj"})
CYRILLIC_FOLD = str.maketrans(
    dict(
        zip(
            "абвгдђежзијклљмнњопрстћуфхцчџш",
            "a b v g d dj e z z i j k l lj m n nj o p r s t c u f h c c dz s".split(),
            strict=True,
        )
    )
)

LOREM_PATTERN = re.compile(
    r"\b(?:lorem\s+ipsum|dolor\s+sit\s+amet|consectetur\s+adipiscing|"
    r"sed\s+do\s+eiusmod|tempor\s+incididunt|ut\s+labore\s+et\s+dolore)\b",
    re.I,
)


def fold_text(text: str) -> str:
    """Casefold and transliterate Serbian Latin/Cyrillic characters to plain ASCII letters."""
    return text.casefold().translate(CYRILLIC_FOLD).translate(SERBIAN_FOLD)


def normalized_words(text: str) -> list[str]:
    """Return folded alphanumeric tokens of length >= 2 containing at least one letter."""
    words = re.findall(r"\w+", fold_text(text))
    return [word for word in words if len(word) >= 2 and any(char.isalpha() for char in word)]


def search_words(text: str) -> set[str]:
    return set(normalized_words(text))


def stem_tokens(words) -> list[str]:
    return [f"#{word[:5]}" for word in words if len(word) >= 6 and word.isalpha()]


def meaningful_terms(terms) -> set[str]:
    return {t for t in terms if " " not in t and not t.startswith("#")}
