from etl.database import load_corpus_database, load_gms_database
from etl.extract import load_corpus_lexicon_entries
from etl.transform import lexicon_entries_from_corpus_to_gms, get_different_words
from etl.load import load_lexicon_entries, load_words, load_lexicon_translations


def transfer_lexicon_entries_from_corpus():
    print('Connecting to databases...')
    corpus_db, corpus_cursor = load_corpus_database()
    gms_db, gms_cursor = load_gms_database()

    print("Extracting lexicon entries from LSFB corpus...")
    corpus_entries = load_corpus_lexicon_entries(corpus_cursor)

    print("Transforming data...")
    lexicon_entries, words = zip(*lexicon_entries_from_corpus_to_gms(corpus_entries))
    filtered_words = get_different_words(words)

    print("Loading data in 'Give Me a Sign' database...")
    load_words(gms_cursor, filtered_words)
    load_lexicon_entries(gms_cursor, lexicon_entries)
    load_lexicon_translations(gms_cursor, lexicon_entries, words)

    corpus_db.close()
    gms_db.commit()
    gms_db.close()
    print('Done.')


if __name__ == "__main__":
    transfer_lexicon_entries_from_corpus()
