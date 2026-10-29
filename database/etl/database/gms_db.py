import psycopg2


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
