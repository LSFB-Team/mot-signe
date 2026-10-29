from etl.schemas.gms import GmsLexiconEntry, GmsWord
from etl.transform import get_different_words


def load_lexicon_entry(cursor, lexicon_entry: GmsLexiconEntry):
    cursor.execute(
        "insert into lexicon_entries values (%s, %s, %s, %s, %s)",
        (
            lexicon_entry.id,
            lexicon_entry.gloss,
            lexicon_entry.video_filename,
            lexicon_entry.source,
            lexicon_entry.author,
        ),
    )


def load_lexicon_entries(cursor, lexicon_entries: list[GmsLexiconEntry]):
    for entry in lexicon_entries:
        load_lexicon_entry(cursor, entry)


def load_word(cursor, word: GmsWord):
    cursor.execute(
        "insert into words values (%s, %s, %s) on conflict (word) do nothing",
        (word.word, word.normalized, word.definition),
    )


def load_words(cursor, words: list[GmsWord]):
    for word in words:
        load_word(cursor, word)


def load_lexicon_translation(
    cursor, entry: GmsLexiconEntry, words: tuple[GmsWord, ...]
):
    for word in words:
        cursor.execute(
            "insert into lexicon_to_words values (%s, %s)", (entry.id, word.word)
        )


def load_lexicon_translations(
    cursor,
    entries: list[GmsLexiconEntry],
    words: list[tuple[GmsWord, ...]],
):
    for entry, entry_words in zip(entries, words):
        entry_words = tuple(get_different_words([entry_words]))
        load_lexicon_translation(cursor, entry, entry_words)
