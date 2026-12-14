"""
Client of the media service (`media/`), which runs every ffmpeg conversion.
"""
import logging

import httpx

from app.config import settings
from app.exceptions import InvalidVideoException, MediaServiceUnavailableException


logger = logging.getLogger(__name__)

# Formats the media service can produce, with their MIME types.
OUTPUT_MEDIA_TYPES: dict[str, str] = {
    "webm": "video/webm",
    "mp4": "video/mp4",
    "gif": "image/gif",
    "webp": "image/webp",
}


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=settings.MEDIA_SERVICE_URL,
        timeout=httpx.Timeout(settings.MEDIA_SERVICE_TIMEOUT, connect=5.0),
    )


async def is_healthy() -> bool:
    """Returns True if the media service answers and has its tools installed."""
    try:
        async with _client() as client:
            response = await client.get("/health")
        return response.status_code == 200
    except httpx.HTTPError:
        return False


async def convert(data: bytes, target_format: str, filename: str = "video", content_type: str | None = None) -> bytes:
    """
    Converts a video with the media service and returns the converted file.

    Raises:
        InvalidVideoException: if the media service can't decode the input.
        MediaServiceUnavailableException: if the service is unreachable or fails.
    """
    if target_format not in OUTPUT_MEDIA_TYPES:
        raise ValueError(f"Unknown format: {target_format}")
    files = {"file": (filename, data, content_type or "application/octet-stream")}
    try:
        async with _client() as client:
            response = await client.post("/convert", params={"format": target_format}, files=files)
    except httpx.HTTPError as err:
        logger.error("Media service unreachable at %s: %r", settings.MEDIA_SERVICE_URL, err)
        raise MediaServiceUnavailableException("The media service is unreachable.") from err

    if response.status_code in (413, 422):
        detail = _detail(response)
        logger.info("Media service rejected a video: %s", detail)
        raise InvalidVideoException(detail)
    if response.status_code != 200:
        detail = _detail(response)
        logger.error("Media service error %s: %s", response.status_code, detail)
        raise MediaServiceUnavailableException(f"The media service failed ({response.status_code}).")
    return response.content


def _detail(response: httpx.Response) -> str:
    try:
        return str(response.json().get("detail"))
    except ValueError:
        return response.text[:500]
