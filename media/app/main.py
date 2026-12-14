"""
MOSI media service: converts sign videos with ffmpeg.

Stateless: each request uploads a file and gets the result back. Nothing is kept
after the response. Internal service, not meant to be exposed on the internet.
"""
import asyncio
import logging
import os
import shutil
import tempfile
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

from app import ffmpeg


MAX_INPUT_BYTES = int(os.environ.get("MEDIA_MAX_INPUT_MB", "50")) * 1024 * 1024
COMMAND_TIMEOUT = float(os.environ.get("MEDIA_COMMAND_TIMEOUT", "90"))
MAX_CONCURRENT_JOBS = int(os.environ.get("MEDIA_MAX_CONCURRENT_JOBS", "2"))

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("media")

app = FastAPI(
    title="MOSI - Media service",
    description="Converts sign videos (WebM, MP4, GIF, WebP) with ffmpeg. Audio is always removed.",
)

# Limits the number of ffmpeg processes running at the same time.
_jobs = asyncio.Semaphore(MAX_CONCURRENT_JOBS)


async def _save_upload(file: UploadFile, work_dir: Path) -> Path:
    """Writes the uploaded file in the work directory, enforcing the size limit."""
    input_path = work_dir / "input"
    size = 0
    with open(input_path, "wb") as out:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_INPUT_BYTES:
                raise HTTPException(413, f"File larger than {MAX_INPUT_BYTES // (1024 * 1024)} MB.")
            out.write(chunk)
    if size == 0:
        raise HTTPException(422, "Empty file.")
    return input_path


def _command_error(err: ffmpeg.CommandError) -> HTTPException:
    if err.returncode == -1:  # missing executable
        return HTTPException(500, err.stderr)
    return HTTPException(422, f"Could not process the video ({err.tool}).\n{err.stderr_tail}")


@app.get("/health")
async def health() -> dict:
    """Checks that ffmpeg, ffprobe and gifsicle are available."""
    missing = [tool for tool in ("ffmpeg", "ffprobe", "gifsicle") if shutil.which(tool) is None]
    if missing:
        raise HTTPException(503, f"Missing tools: {', '.join(missing)}")
    return {"status": "ok"}


@app.post("/probe")
async def probe(file: Annotated[UploadFile, File()]) -> dict:
    """Returns information about a media file (container, duration, streams)."""
    with tempfile.TemporaryDirectory(prefix="mosi-probe-") as tmp:
        input_path = await _save_upload(file, Path(tmp))
        try:
            return await ffmpeg.probe(input_path, COMMAND_TIMEOUT)
        except ffmpeg.CommandError as err:
            raise _command_error(err) from err
        except ffmpeg.CommandTimeout as err:
            raise HTTPException(504, str(err)) from err


@app.post("/convert")
async def convert(
    file: Annotated[UploadFile, File()],
    format: Annotated[Literal["webm", "mp4", "gif", "webp"], Query()] = "webm",
) -> FileResponse:
    """
    Converts a video. Presets:

    - `webm`: VP9, max 720p (used to normalize uploads);
    - `mp4`: H.264, max 720p, fast start;
    - `gif`: 15 fps, max 480p, optimized palette;
    - `webp`: animated, 15 fps, max 480p.
    """
    output_format = ffmpeg.FORMATS[format]
    work_dir = Path(tempfile.mkdtemp(prefix="mosi-convert-"))
    cleanup = BackgroundTask(shutil.rmtree, work_dir, ignore_errors=True)
    try:
        input_path = await _save_upload(file, work_dir)
        output_path = work_dir / f"output.{output_format.extension}"
        async with _jobs:
            await ffmpeg.convert(input_path, output_path, format, work_dir, COMMAND_TIMEOUT)
    except ffmpeg.CommandError as err:
        shutil.rmtree(work_dir, ignore_errors=True)
        raise _command_error(err) from err
    except ffmpeg.CommandTimeout as err:
        shutil.rmtree(work_dir, ignore_errors=True)
        raise HTTPException(504, str(err)) from err
    except BaseException:
        shutil.rmtree(work_dir, ignore_errors=True)
        raise
    logger.info(
        "Converted %s (%s) to %s: %d bytes.",
        file.filename, file.content_type, format, output_path.stat().st_size,
    )
    return FileResponse(
        output_path,
        media_type=output_format.media_type,
        filename=f"video.{output_format.extension}",
        background=cleanup,
    )
