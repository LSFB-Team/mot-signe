import os
from pathlib import Path

from sqlalchemy import select
from tqdm import tqdm

from app.database import async_session
from app.models.lexicon_entry_model import LexiconEntry
from app.services import download_service


async def precompute_gif_files():
    print("Precompute missing gif files...")
    async with async_session() as session:
        statement = select(LexiconEntry)
        entries = (await session.scalars(statement)).all()
        for lexicon_entry in tqdm(list(entries)):
            video_path = Path(f"static/videos/{lexicon_entry.video_filename}")
            gif_path = f"static/videos/gif/{lexicon_entry.id}.gif"
            if not os.path.isfile(video_path):
                continue
            if os.path.isfile(gif_path):
                continue
            await download_service.convert_video(
                video_file_path=video_path,
                video_mime_type=lexicon_entry.mime_type,
                target_extension='gif',
                target_output_path=f"static/videos/converted/{lexicon_entry.id}.gif",
            )
    print("Gif precomputation finished.")
