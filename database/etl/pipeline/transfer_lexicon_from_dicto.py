from etl.database.lsfb_dicto import load_dicto_signs
from etl.database.gms_db import load_gms_database
from etl.transform.lsfb_dicto import signs_from_dicto_to_lexicon_entries
from etl.transform.words import get_different_words
from etl.load.lexicon_entry import load_words, load_lexicon_entries, load_lexicon_translations


def transfer_lexicon_from_dicto():
    print('Loading Dicto data and connecting to GMS database...')
    gms_db, gms_cursor = load_gms_database()
    signs = load_dicto_signs()

    print("Extracting lexicon entries from Dicto LSFB data...")
    entries, entries_words = signs_from_dicto_to_lexicon_entries(signs)

    filtered_words = get_different_words(entries_words)

    print("Loading data in 'Give Me a Sign' database...")
    load_words(gms_cursor, filtered_words)
    load_lexicon_entries(gms_cursor, entries)
    load_lexicon_translations(gms_cursor, entries, entries_words)

    gms_db.commit()
    gms_db.close()
    print('Done.')


if __name__ == '__main__':
    transfer_lexicon_from_dicto()
