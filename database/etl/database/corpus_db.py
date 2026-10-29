import mysql.connector


def load_corpus_database(host="localhost", user="lsfb", database="lsfb", password="password", port=3306):
    db = mysql.connector.connect(
        host=host,
        user=user,
        database=database,
        password=password,
        port=port,
    )
    cursor = db.cursor()
    return db, cursor


if __name__ == "__main__":
    db, cursor = load_corpus_database()
    db.close()
