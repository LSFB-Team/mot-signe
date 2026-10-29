from uuid import uuid4
from pathlib import Path

from etl.schemas.gms import GmsLexiconEntry, GmsWord
from etl.transform.words import clean_word, normalize_word


def signs_from_dicto_to_lexicon_entries(signs: dict):
    entries = []
    entries_words = []
    for gloss, sign_data in signs.items():
        filename = Path(sign_data["adult_video"]).name.replace(".mp4", ".webm")
        entry = GmsLexiconEntry(
            id=str(uuid4()),
            gloss=gloss.strip().lower(),
            video_filename=f"dicto_lsfb/adult/{filename}",
            source="Dicto LSFB",
            author="Dicto LSFB",
        )
        words = tuple(
            [
                GmsWord(
                    word=clean_word(word),
                    normalized=normalize_word(word),
                )
                for word in sign_data["translations"]
            ]
        )

        entries.append(entry)
        entries_words.append(words)
    return entries, entries_words
