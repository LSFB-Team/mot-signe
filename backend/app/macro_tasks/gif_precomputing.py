"""
Precomputes the GIF version of every entry, so that the first download is instant.

Usage (from backend/, with the media service running):
    python -m app.macro_tasks.gif_precomputing
"""
import asyncio

from sqlalchemy import select
from tqdm import tqdm

import app.media_client as media_client
import app.video_storage as video_storage
from app.database import async_session_factory
from app.exceptions import InvalidVideoException
from app.models import LexiconEntry


async def precompute_gif_files():
    async with async_session_factory() as session:
        entries = (await session.scalars(select(LexiconEntry))).all()
    failed = 0
    for entry in tqdm(entries):
        gif_path = video_storage.converted_path(entry.id, "gif")
        if gif_path.is_file():
            continue
        try:
            data = await video_storage.read_source(entry.video_filename)
            gif = await media_client.convert(data, "gif", entry.video_filename, entry.mime_type)
        except (FileNotFoundError, InvalidVideoException) as err:
            failed += 1
            tqdm.write(f"Entry {entry.id} ({entry.video_filename}): {err!r}")
            continue
        await video_storage.write_atomic(gif_path, gif)
    print(f"GIF precomputation finished ({failed} failures).")


if __name__ == "__main__":
    asyncio.run(precompute_gif_files())
