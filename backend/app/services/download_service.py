import asyncio
import os
import shutil
import tempfile
import uuid
from pathlib import Path
import aiofiles

from fastapi import HTTPException, UploadFile
from fastapi.responses import FileResponse


async def run_command(command: list[str], verbose: bool = False):
    if verbose:
        print(" ".join(command))
    try:
        process = await asyncio.create_subprocess_exec(
            command[0],  # The path to the executable
            *command[1:],  # The arguments to the command
            stdout=asyncio.subprocess.PIPE,  # Capture standard output
            stderr=asyncio.subprocess.PIPE,  # Capture standard error
        )
        stdout, stderr = await process.communicate()
        stderr_text = None
        if verbose:
            stdout_text = stdout.decode("utf-8", errors="replace").strip()
            stderr_text = stderr.decode("utf-8", errors="replace").strip()
            if stdout_text:
                print(f"STDOUT:\n{stdout_text}")
            if stderr_text:
                print(f"STDERR:\n{stderr_text}")
        if process.returncode != 0:
            tool_name = command[0]
            # Include stderr in the detail if available, as it often contains the error reason
            detail_msg = (
                f"Error during {tool_name} processing (code {process.returncode})."
            )
            if stderr_text:
                detail_msg += f" Error details: {stderr_text}"
            if verbose:
                print(detail_msg)
            raise RuntimeError(detail_msg)
    except FileNotFoundError as err:
        tool_name = command[0]
        raise HTTPException(
            status_code=500,
            detail=f"'{tool_name}' not found in the server. Please ensure it's installed and accessible.",
        ) from err
    except Exception as err:
        if verbose:
            print(err)
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred during async processing.",
        ) from err


async def convert_video_to_gif(
    input_path: str,
    palette_path: str,
    intermediate_gif_path: str,
    output_filepath: str,
    target_height: int = 480,
    target_fps: int = 25,
    target_lossiness: int = 90,
    optimize_gifs: bool = False,
    verbose: bool = False,
):
    # 1. Create a custom color palette from the video
    ffmpeg_palette_cmd = [
        "ffmpeg",
        "-i",
        input_path,
        "-vf",
        f"fps={target_fps},scale=-1:{target_height}:flags=lanczos,palettegen",
        "-y",
        palette_path,
    ]
    await run_command(ffmpeg_palette_cmd, verbose=verbose)

    if not optimize_gifs:
        intermediate_gif_path = output_filepath

    # 2. Create a GIF images rom the video. This image is too big (~40MB) to be sent to the user.
    ffmpeg_gif_cmd = [
        "ffmpeg",
        "-i",
        input_path,
        "-i",
        palette_path,
        "-filter_complex",
        f"[0:v]fps={target_fps},scale=-1:{target_height}:flags=lanczos[scaled];[scaled][1:v]paletteuse",
        "-y",
        intermediate_gif_path,
    ]
    await run_command(ffmpeg_gif_cmd, verbose=verbose)

    if optimize_gifs:
        # 3. Optimize the GIF image
        gifsicle_cmd = [
            "gifsicle",
            "-O2",
            f"--lossy={target_lossiness}",
            "-o",
            output_filepath,
            intermediate_gif_path,
        ]
        await run_command(gifsicle_cmd)


async def convert_video_to_video(
    input_path: str, output_path: str, codec: str = "libx264"
):
    ffmpeg_command = [
        "ffmpeg",
        "-i",
        input_path,
        "-c:v",
        codec,
        output_path,
    ]
    await run_command(ffmpeg_command)


async def convert_uploaded_video(
    input_video_file: UploadFile,
    target_filepath: str,
    target_extension: str = "webm",
):
    input_ext = input_video_file.filename.split(".")[-1].lower()
    input_mime_type = input_video_file.content_type
    temp_fd, temp_path = tempfile.mkstemp(suffix='.' + input_ext)
    os.close(temp_fd)
    try:
        async with aiofiles.open(temp_path, "wb") as out_file:
            while content := await input_video_file.read(1024 * 1024):
                await out_file.write(content)
        return await convert_video(
            Path(temp_path),
            input_mime_type,
            target_output_path=target_filepath,
            target_extension=target_extension,
        )
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


async def convert_video(
    video_file_path: Path,
    video_mime_type: str,
    target_output_path: str,
    target_extension: str = "gif",
    target_image_fps: int = 25,
    target_image_height: int = 480,
    verbose: bool = False,
):
    if target_extension == "gif":
        out_mime_type = "image/gif"
    elif target_extension == "webp":
        out_mime_type = "image/webp"
    elif target_extension == "mp4":
        out_mime_type = "video/mp4"
    elif target_extension == "webm":
        out_mime_type = "video/webm"
    else:
        raise HTTPException(
            status_code=400,
            detail=f"the user provided an unknown or invalid file extension: {target_extension}.",
        )
    output_filename = f"{video_file_path.stem}.{target_extension}"
    out_path = target_output_path
    if os.path.isfile(out_path):
        return FileResponse(
            path=out_path, media_type=out_mime_type, filename=output_filename
        )

    # Generate unique filenames to avoid conflicts
    unique_id = uuid.uuid4()
    input_path = str(video_file_path)
    palette_path = f"static/videos/tmp/{unique_id}_palette.png"
    intermediate_gif_path = f"static/videos/tmp/{unique_id}_intermediate.gif"

    try:
        if out_mime_type == video_mime_type:
            if target_output_path is None:
                out_path = input_path
            else:
                shutil.copyfile(input_path, out_path)
        elif target_extension == "gif":
            await convert_video_to_gif(
                input_path, palette_path, intermediate_gif_path, out_path, verbose=verbose,
            )
        elif target_extension == "webp":
            ffmpeg_command = [
                "ffmpeg",
                "-i",
                input_path,
                "-vf",
                f"fps={target_image_fps},scale=-1:{target_image_height}:flags=lanczos",
                "-c:v",
                "libwebp",
                "-lossless",
                "0",
                "-q:v",
                "80",
                "-compression_level",
                "6",
                "-loop",
                "0",
                "-an",
                "-y",
                out_path,
            ]
            await run_command(ffmpeg_command)
        elif target_extension == "mp4":
            ffmpeg_command = [
                "ffmpeg",
                "-i",
                input_path,
                "-c:v",
                "libx264",
                "-crf",
                "23",
                "-preset",
                "medium",
                out_path,
            ]
            await run_command(ffmpeg_command)
        elif target_extension == "webm":
            ffmpeg_command = [
                "ffmpeg",
                "-i",
                input_path,
                "-c:v",
                "libvpx-vp9",
                "-b:v",
                "1M",
                out_path,
            ]
            await run_command(ffmpeg_command)
        return FileResponse(
            path=out_path, media_type=out_mime_type, filename=output_filename
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An internal server error occurred during GIF conversion.",
        )
    finally:
        pass
        # TODO: fix this. Idea: we could save the files to avoid reconverting them each time.
        # shutil.rmtree(temp_dir)
        # This issue here is that FileResponse does have the file if we deleted it before sending it to the user.
