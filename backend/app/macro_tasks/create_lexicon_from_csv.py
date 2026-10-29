import asyncio
import json

from dotenv import load_dotenv

load_dotenv()

from app.database import async_session
from app.services.lexicon_service import create_lexicon
from app.services.lexicon_entry_service import new_entry_for_existing_video
from app.services.user_service import get_user_from_id
from app.schemas import NewLexiconSchema, NewLexiconEntrySchema


async def import_lexicons_from_json(json_path: str, as_user_id: str):
    with open(json_path, 'r', encoding='utf-8') as file:
        lexicon_data = json.loads(file.read())
    lexicon_name, entries = lexicon_data['lexicon_name'], lexicon_data['entries']

    async with async_session() as session:
        user = await get_user_from_id(as_user_id, session)
        print("Creating lexicon...")
        lex_membership = await create_lexicon(session, user, NewLexiconSchema(name=lexicon_name, description=""), public=True)
        lex_id = lex_membership.lexicon.id
        print("Lexicon created:", lex_id)
        for entry in entries:
            print(f"Adding new entry [{', '.join(entry['words'])}]...", end='')
            await new_entry_for_existing_video(
                video_path=entry['filepath'],
                new_entry=NewLexiconEntrySchema(words=entry['words'], lexicon_ids=[lex_membership.lexicon.id]),
                mime_type=entry['mime_type'],
                session=session,
                lexicon_id=lex_id,
            )
            print("Added.")



if __name__ == "__main__":
    coroutine = import_lexicons_from_json(
        r"C:\Users\ppoitier\Documents\Dev\projects\lsfb-video-fetching\entries.json",
        "a955888b-587c-4ff4-89ad-a36ff6c08bab"
    )
    asyncio.run(coroutine)
