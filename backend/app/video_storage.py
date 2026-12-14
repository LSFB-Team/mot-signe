"""
Storage of the sign videos.

This module is the only place that knows where video files live. Today they are
in `static/videos/` (served publicly by the `/static` mount); `video_filename`
is a path relative to that folder. Later, `video_filename` may also be a URL and
the delivery may be protected: only this module should have to change.
"""
import logging
import os
import tempfile
from pathlib import Path

import aiofiles
import aiofiles.os


logger = logging.getLogger(__name__)

VIDEOS_DIR = Path("static/videos")
UPLOADS_SUBDIR = "uploads"
CONVERTED_DIR = VIDEOS_DIR / "converted"


def source_path(video_filename: str) -> Path:
    """Local path of the original video of an entry."""
    return VIDEOS_DIR / video_filename


def upload_filename(entry_id: str) -> str:
    """`video_filename` given to a newly uploaded sign."""
    return f"{UPLOADS_SUBDIR}/{entry_id}.webm"


def converted_path(entry_id: str, extension: str) -> Path:
    """Cache path of the conversion of an entry's video into another format."""
    return CONVERTED_DIR / f"{entry_id}.{extension}"


async def read_source(video_filename: str) -> bytes:
    """
    Returns the original video of an entry.

    Raises:
        FileNotFoundError: if the file is missing.
    """
    async with aiofiles.open(source_path(video_filename), "rb") as f:
        return await f.read()


async def write_atomic(path: Path, data: bytes) -> None:
    """
    Writes a file atomically: readers either see the previous state or the full
    file, never a partial one (e.g. after a crash during a conversion).
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.", suffix=".tmp")
    os.close(fd)
    try:
        async with aiofiles.open(tmp_path, "wb") as f:
            await f.write(data)
        await aiofiles.os.replace(tmp_path, path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        raise


async def save_upload(video_filename: str, data: bytes) -> None:
    """Stores the (already normalized) video of a new entry."""
    await write_atomic(source_path(video_filename), data)


def delete_entry_files(entry_id: str, video_filename: str) -> None:
    """
    Deletes the files of a deleted entry: its uploaded video and its converted copies.
    Videos of imported corpora (outside `uploads/`) are never deleted.
    """
    paths = [converted_path(entry_id, ext) for ext in ("webm", "mp4", "gif", "webp")]
    if video_filename.startswith(f"{UPLOADS_SUBDIR}/"):
        paths.append(source_path(video_filename))
    for path in paths:
        try:
            path.unlink(missing_ok=True)
        except OSError as err:
            logger.warning("Could not delete %s: %r", path, err)
