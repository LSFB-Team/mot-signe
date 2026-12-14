"""
Creates a public lexicon from a JSON file describing videos already present in
`static/videos/`.

JSON format:
    {
        "lexicon_name": "...",
        "entries": [{"filepath": "corpus/xyz.webm", "mime_type": "video/webm", "words": ["..."]}]
    }

Usage (from backend/):
    python -m app.macro_tasks.create_lexicon_from_csv entries.json <admin_user_id>
"""
import argparse
import asyncio
import json

from app.database import async_session_factory
from app.services.lexicon_service import create_lexicon
from app.services.lexicon_entry_service import new_entry_for_existing_video
from app.services.user_service import get_user_from_id
from app.schemas import NewLexiconSchema, NewLexiconEntrySchema


async def import_lexicons_from_json(json_path: str, as_user_id: str):
    with open(json_path, "r", encoding="utf-8") as file:
        lexicon_data = json.load(file)
    lexicon_name, entries = lexicon_data["lexicon_name"], lexicon_data["entries"]

    async with async_session_factory() as session:
        user = await get_user_from_id(as_user_id, session)
        if user is None:
            raise SystemExit(f"User {as_user_id} not found.")
        print("Creating lexicon...")
        lex_membership = await create_lexicon(
            session, user, NewLexiconSchema(name=lexicon_name, description=""), public=True
        )
        lex_id = lex_membership.lexicon.id
        print("Lexicon created:", lex_id)
        for entry in entries:
            print(f"Adding new entry [{', '.join(entry['words'])}]...", end="")
            await new_entry_for_existing_video(
                video_path=entry["filepath"],
                new_entry=NewLexiconEntrySchema(words=entry["words"], lexicon_ids=[lex_id]),
                mime_type=entry["mime_type"],
                session=session,
                lexicon_id=lex_id,
            )
            print(" added.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("json_path", help="JSON file describing the lexicon and its entries.")
    parser.add_argument("user_id", help="Id of the user who becomes the admin of the lexicon.")
    args = parser.parse_args()
    asyncio.run(import_lexicons_from_json(args.json_path, args.user_id))
