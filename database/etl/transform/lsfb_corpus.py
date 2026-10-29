from uuid import uuid4

from etl.schemas.corpus.lexicon_entry import CorpusLexiconEntry
from etl.schemas.gms.lexicon_entry import GmsLexiconEntry
from etl.schemas.gms.gmsword import GmsWord as GmsWord
from etl.transform.words import clean_word, normalize_word


def lexicon_entry_from_corpus_to_gms(lexicon_entry: CorpusLexiconEntry) -> tuple[GmsLexiconEntry, tuple[GmsWord, ...]]:
    new_entry = GmsLexiconEntry(
        id=str(uuid4()),
        gloss=lexicon_entry.gloss.strip().lower(),
        video_filename=lexicon_entry.gif_filename.replace('.gif', '.webm'),
        source='corpus',
        author='corpus',
    )
    new_words = tuple([GmsWord(
        word=clean_word(word),
        normalized=normalize_word(word),
    ) for word in lexicon_entry.keywords])
    return new_entry, new_words


def lexicon_entries_from_corpus_to_gms(
        lexicon_entries: list[CorpusLexiconEntry]
) -> list[tuple[GmsLexiconEntry, tuple[GmsWord, ...]]]:
    return [lexicon_entry_from_corpus_to_gms(entry) for entry in lexicon_entries]
