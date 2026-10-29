from unidecode import unidecode

from etl.schemas.gms import GmsWord


def clean_word(word: str) -> str:
    return word.strip().lower()


def normalize_word(word: str) -> str:
    return unidecode(clean_word(word))


def get_different_words(words: list[tuple[GmsWord]]) -> list[GmsWord]:
    words = sum(words, start=tuple())
    added_words = set()
    kept_words = []
    for word in words:
        if word.word in added_words:
            continue
        kept_words.append(word)
        added_words.add(word.word)
    return kept_words
