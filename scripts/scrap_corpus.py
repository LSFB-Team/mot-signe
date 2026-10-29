from sqlalchemy import create_engine
from sqlalchemy import text
import json
import urllib.request
from urllib.error import HTTPError
import os
from http.client import InvalidURL

database_url = "mysql+pymysql://lsfb:password@localhost/lsfb?charset=utf8mb4"
corpus_url = "https://www.corpus-lsfb.be/img/pictures"
dest_folder = "./outputs/corpus"

engine = create_engine(database_url)

gif_found = {}
gif_not_found = {}
data = {}


def download_gif(url: str):
    if url:
        gif_name = url.split("/")[-1]
        if not os.path.exists(f"{dest_folder}/videos/{gif_name}"):
            print(f"Downloading {gif_name}")
            urllib.request.urlretrieve(url, f"{dest_folder}/videos/{gif_name}")


with engine.connect() as con:
    query = text("SELECT * FROM lsfb_lex")
    rs = con.execute(query)
    for row in rs:
        gloss = row[1]
        video_file = row[3]
        video_url = f"{corpus_url}/{video_file}"
        gloss_name_url = f"{corpus_url}/{gloss}.gif"

        translations = row[4].split(",")
        translations = [t.strip() for t in translations]

        data[gloss] = {"video": video_url, "translations": translations}

        try:
            download_gif(video_url)
            gif_found[gloss] = data[gloss]
        except HTTPError as e:
            gif_not_found[gloss] = data[gloss]

        try:
            download_gif(gloss_name_url)
        except HTTPError as e:
            print("no gloss gif")
        except InvalidURL:
            print("No gloss gif possible")
        except UnicodeEncodeError:
            print("don't like the encoding")


with open(f"{dest_folder}/signs.json", "w") as outfile:
    json.dump(data, outfile, indent=4, ensure_ascii=False)

with open(f"{dest_folder}/signs_gif_found.json", "w") as outfile:
    json.dump(gif_found, outfile, indent=4, ensure_ascii=False)

with open(f"{dest_folder}/signs_gif_not_found.json", "w") as outfile:
    json.dump(gif_not_found, outfile, indent=4, ensure_ascii=False)
