import json


def load_dicto_signs(
    signs_filepath="/home/jeromefink/Documents/signs_with_videos.json",
):
    with open(signs_filepath, "r", encoding="utf-8") as file:
        return json.load(file)
