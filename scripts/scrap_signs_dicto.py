import pandas as pd
import os
import urllib.request
import time
import json
import numpy as np

# "https://www.lsfb.be/dicto/page/fichier/video/va/ss/aerographe_1.mp4"
# "https://www.lsfb.be/dicto/page/fichier/video/vj/ss/aerographe_1.mp4"

dicto_url = "https://www.lsfb.be/dicto/page/fichier/video"
dest_folder = "./outputs/dicto"


def download_video(name):
    adult_url = f"{dicto_url}/va/ss/{name}.mp4"
    junior_url = f"{dicto_url}/vj/ss/{name}.mp4"

    request_performed = False

    # download adult video
    try:
        if os.path.exists(f"{dest_folder}/videos/adult/{name}.mp4"):
            print(f"Video {name} already exists")
        else:
            urllib.request.urlretrieve(
                adult_url, f"{dest_folder}/videos/adult/{name}.mp4"
            )
            request_performed = True
    except Exception as e:
        print(e)
        print(f"Error downloading adult video for {name}")

    # download junior video
    try:
        if os.path.exists(f"{dest_folder}/videos/junior/{name}.mp4"):
            print(f"Video {name} already exists")
        else:
            urllib.request.urlretrieve(
                junior_url, f"{dest_folder}/videos/junior/{name}.mp4"
            )
            request_performed = True
    except Exception as e:
        print(e)
        print(f"Error downloading junior video for {name}")

    if request_performed:
        time.sleep(1)


def create_json(name, translations):
    signs_info = {}

    if os.path.exists(f"{dest_folder}/videos/adult/{name}.mp4"):
        signs_info["adult_video"] = f"{dicto_url}/va/ss/{name}.mp4"
    else:
        signs_info["adult_video"] = ""

    if os.path.exists(f"{dest_folder}/videos/junior/{name}.mp4"):
        signs_info["junior_video"] = f"{dicto_url}/vj/ss/{name}.mp4"
    else:
        signs_info["junior_video"] = ""

    # clean name
    to_delete = [
        "_1",
        "_2",
        "_3",
        "_4",
        "_A",
        "_B",
        "_C",
        "_D",
    ]
    for to_del in to_delete:
        name = name.replace(to_del, "")

    name = name.replace("_", " ")
    translations.append(name)

    signs_info["translations"] = list(set(translations))
    return signs_info


# Create dest video folder
if not os.path.exists(dest_folder):
    os.makedirs(dest_folder)

if not os.path.exists(dest_folder + "/videos/adult"):
    os.makedirs(dest_folder + "/videos/adult")

if not os.path.exists(dest_folder + "/videos/junior"):
    os.makedirs(dest_folder + "/videos/junior")

# Read the CSV file
df = pd.read_csv("./ressources/signes_dicto.csv", dtype=str)

# loop over the rows
all_signs = {}

for index, row in df.iterrows():
    sign_name = row["Name"].strip()

    translations = row["French"]
    if isinstance(translations, float):
        translations = []
    else:
        translations = translations.split(",")
        translations = [x.strip() for x in translations]

    # download the video
    download_video(sign_name)

    # create the json
    all_signs[sign_name] = create_json(sign_name, translations)


# save pretty json utf8
with open(f"{dest_folder}/signs.json", "w") as outfile:
    json.dump(all_signs, outfile, indent=4, ensure_ascii=False)
