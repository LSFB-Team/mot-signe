"""
ffmpeg presets and helpers used by the media service.

Every preset drops the audio track (sign videos don't need it) and keeps even
dimensions, which the H.264/VP9 encoders require.
"""
import asyncio
import json
import logging
import time
from dataclasses import dataclass
from pathlib import Path


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class OutputFormat:
    extension: str
    media_type: str


FORMATS: dict[str, OutputFormat] = {
    "webm": OutputFormat("webm", "video/webm"),
    "mp4": OutputFormat("mp4", "video/mp4"),
    "gif": OutputFormat("gif", "image/gif"),
    "webp": OutputFormat("webp", "image/webp"),
}

# Videos are scaled down to this height (never up).
VIDEO_MAX_HEIGHT = 720
IMAGE_MAX_HEIGHT = 480
IMAGE_FPS = 15


class CommandError(Exception):
    """An external command exited with an error."""

    def __init__(self, tool: str, returncode: int, stderr: str):
        super().__init__(f"{tool} exited with code {returncode}")
        self.tool = tool
        self.returncode = returncode
        self.stderr = stderr

    @property
    def stderr_tail(self) -> str:
        """The last lines of stderr, where ffmpeg writes the actual error."""
        return "\n".join(self.stderr.strip().splitlines()[-8:])


class CommandTimeout(Exception):
    """An external command took too long and was killed."""


def _scale_filter(max_height: int) -> str:
    # -2: width computed from the aspect ratio and rounded to an even number.
    # min(..., ih): never upscale. The height is made even too.
    return f"scale=-2:'trunc(min({max_height},ih)/2)*2':flags=lanczos"


def build_commands(input_path: Path, output_path: Path, fmt: str, work_dir: Path) -> list[list[str]]:
    """
    Returns the commands converting `input_path` into `output_path` in the given format.

    Raises:
        ValueError: if the format is unknown.
    """
    base = ["ffmpeg", "-hide_banner", "-nostdin", "-y", "-i", str(input_path), "-an", "-sn", "-dn"]
    if fmt == "webm":
        return [base + [
            "-vf", _scale_filter(VIDEO_MAX_HEIGHT),
            "-c:v", "libvpx-vp9", "-crf", "32", "-b:v", "0",
            "-deadline", "good", "-cpu-used", "4", "-row-mt", "1",
            "-pix_fmt", "yuv420p",
            "-f", "webm", str(output_path),
        ]]
    if fmt == "mp4":
        return [base + [
            "-vf", _scale_filter(VIDEO_MAX_HEIGHT),
            "-c:v", "libx264", "-crf", "23", "-preset", "medium",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-f", "mp4", str(output_path),
        ]]
    if fmt == "gif":
        raw_gif = work_dir / "raw.gif"
        palette_filter = (
            f"fps={IMAGE_FPS},{_scale_filter(IMAGE_MAX_HEIGHT)},split[a][b];"
            "[a]palettegen=stats_mode=diff[p];"
            "[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle"
        )
        return [
            base + ["-filter_complex", palette_filter, "-loop", "0", "-f", "gif", str(raw_gif)],
            ["gifsicle", "-O3", "--lossy=80", "-o", str(output_path), str(raw_gif)],
        ]
    if fmt == "webp":
        return [base + [
            "-vf", f"fps={IMAGE_FPS},{_scale_filter(IMAGE_MAX_HEIGHT)}",
            "-c:v", "libwebp", "-lossless", "0", "-q:v", "75",
            "-compression_level", "6", "-loop", "0",
            "-f", "webp", str(output_path),
        ]]
    raise ValueError(f"Unknown format: {fmt}")


async def run_command(command: list[str], timeout: float) -> str:
    """
    Runs a command and returns its stdout.

    Raises:
        CommandError: on a non-zero exit code (or a missing executable).
        CommandTimeout: if the command is still running after `timeout` seconds.
    """
    tool = command[0]
    logger.debug("Running: %s", " ".join(command))
    start = time.monotonic()
    try:
        process = await asyncio.create_subprocess_exec(
            *command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
        )
    except FileNotFoundError as err:
        raise CommandError(tool, -1, f"'{tool}' is not installed.") from err
    try:
        stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=timeout)
    except asyncio.TimeoutError as err:
        process.kill()
        await process.wait()
        raise CommandTimeout(f"{tool} took more than {timeout:.0f}s.") from err
    elapsed = time.monotonic() - start
    if process.returncode != 0:
        stderr_text = stderr.decode("utf-8", errors="replace")
        logger.warning("%s failed (code %s) after %.2fs:\n%s", tool, process.returncode, elapsed, stderr_text[-2000:])
        raise CommandError(tool, process.returncode, stderr_text)
    logger.info("%s done in %.2fs", tool, elapsed)
    return stdout.decode("utf-8", errors="replace")


async def convert(input_path: Path, output_path: Path, fmt: str, work_dir: Path, timeout: float) -> None:
    """Converts a video file; see `build_commands` for the presets."""
    for command in build_commands(input_path, output_path, fmt, work_dir):
        await run_command(command, timeout)


async def probe(input_path: Path, timeout: float) -> dict:
    """Returns a short summary of a media file (container, duration, streams)."""
    output = await run_command(
        [
            "ffprobe", "-v", "error", "-print_format", "json",
            "-show_format", "-show_streams", str(input_path),
        ],
        timeout,
    )
    data = json.loads(output)
    fmt = data.get("format", {})
    streams = [
        {
            key: stream.get(key)
            for key in ("index", "codec_type", "codec_name", "width", "height", "avg_frame_rate", "pix_fmt", "duration")
            if stream.get(key) is not None
        }
        for stream in data.get("streams", [])
    ]
    duration = fmt.get("duration")
    return {
        "format_name": fmt.get("format_name"),
        "duration": float(duration) if duration else None,
        "size": int(fmt["size"]) if fmt.get("size") else None,
        "bit_rate": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
        "streams": streams,
    }
