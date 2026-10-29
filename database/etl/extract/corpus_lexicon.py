from mysql.connector.cursor import MySQLCursor

from etl.schemas.corpus.lexicon_entry import CorpusLexiconEntry
import os

VIDEO_PATH = "../backend/static/videos/corpus_lsfb"


def get_url(gloss: str, url: str):
    gloss_gif = f"{VIDEO_PATH}/{gloss}.webm"

    if os.path.exists(gloss_gif):
        return f"corpus_lsfb/{gloss}.gif"

    url_gif = url.replace(".gif", ".webm")
    url_gif = f"{VIDEO_PATH}/{url_gif}"
    if os.path.exists(url_gif):
        return f"corpus_lsfb/{url}"

    return None


def load_corpus_lexicon_entries(cursor: MySQLCursor):
    cursor.execute(
        """
        select libele_voc, url_img, mot_cle as words
        from lsfb_lex
        where   url_img is not null and
                length(mot_cle) > 1 and 
                libref=0 and
                img_update=1
        """
    )
    results = cursor.fetchall()

    lexicon_entries = []
    for gloss, img_url, mot_cle in results:

        url = get_url(gloss, img_url)

        if url == None:
            continue

        entry = CorpusLexiconEntry(
            gloss=gloss,
            gif_filename=url,
            keywords=tuple(mot_cle.split(",")),
        )
        lexicon_entries.append(entry)

    return lexicon_entries
