import csv
import psycopg2
from uuid import uuid4


PASSWORD = "$2b$12$rvVcvAV0wiuk4TbUW0tcOuzAwB.X85/MYw0qbmYI8fBMJdeuk2Vku"
COMMUNITIES = ["74746975-cdd2-4621-bc39-594703f7dd9b"]


def load_gms_database(
    host="localhost",
    user="gmas",
    database="give_me_a_sign",
    password="password",
    port=5432,
):
    con = psycopg2.connect(
        host=host,
        database=database,
        user=user,
        password=password,
        port=port,
    )
    cursor = con.cursor()
    return con, cursor


def create_user(name, surname, username, email, cursor):
    user_id = str(uuid4())
    cursor.execute(
        "insert into users values (%s, %s, %s, %s, %s, %s)",
        (user_id, username, email, name, surname, PASSWORD),
    )
    return user_id


def add_to_communities(user_id, community_id, cursor):
    cursor.execute(
        "insert into community_memberships values (%s, %s, %s, %s)",
        (user_id, community_id, "t", "t"),
    )


gms_db, gms_cursor = load_gms_database()

with open("./scripts/ressources/website_users.csv", newline="") as csvfile:
    spamreader = csv.reader(csvfile)
    for row in spamreader:
        name = row[1]
        surname = row[0]
        username = row[2]
        email = row[3]

        user_id = create_user(name, surname, username, email, gms_cursor)

        for commu in COMMUNITIES:
            add_to_communities(user_id, commu, gms_cursor)


gms_db.commit()
gms_db.close()
