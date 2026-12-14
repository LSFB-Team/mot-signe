import os
from sqlalchemy import select

from app.database import async_session_factory
from app.models import LexiconEntry


async def check_missing_video_files():
    print("Checking video files...")
    async with async_session_factory() as session:
        statement = select(LexiconEntry)
        entries = (await session.scalars(statement)).all()
        total = 0
        missing = 0
        for lexicon_entry in entries:
            if not os.path.isfile(f"static/videos/{lexicon_entry.video_filename}"):
                print(f"Missing video for entry {lexicon_entry.id}: {lexicon_entry.video_filename}")
                missing += 1
            total += 1
        print(f"{missing}/{total} video files are missing.")


if __name__ == "__main__":
    # Usage (from backend/): python -m app.macro_tasks.check_missing_videos
    import asyncio

    asyncio.run(check_missing_video_files())
