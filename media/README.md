# MOSI media service

Small stateless FastAPI service that converts sign videos with ffmpeg. The backend sends it every uploaded video (normalized to WebM) and every download in another format (MP4, GIF, WebP). Nothing is stored: each request uploads a file and gets the result back.

It is internal: in production only the backend reaches it (`http://media:8000` on the compose network). `compose.dev.yml` exposes it on `localhost:${MEDIA_PORT:-8001}` for debugging.

## API

Interactive docs: http://localhost:8001/docs

- `GET /health`: checks that `ffmpeg`, `ffprobe` and `gifsicle` are installed.
- `POST /probe` (multipart `file`): container, duration, size and streams of a file.
- `POST /convert?format=webm|mp4|gif|webp` (multipart `file`): the converted file.

| Format | Preset |
|--------|--------|
| `webm` | VP9 CRF 32, max 720p (used for uploads) |
| `mp4`  | H.264 CRF 23, max 720p, `+faststart` |
| `gif`  | 15 fps, max 480p, optimized palette, then `gifsicle -O3 --lossy=80` |
| `webp` | animated, 15 fps, max 480p, quality 75 |

All presets remove the audio track, never upscale, keep even dimensions and output `yuv420p` (videos).

Errors: `422` when ffmpeg can't decode the input (the end of ffmpeg's stderr is in `detail`), `413` when the file is too large, `504` when a command times out. Each command, its duration and its errors are logged (`docker logs mosi_media`).

```sh
curl -F "file=@sign.webm" "http://localhost:8001/convert?format=gif" -o sign.gif
curl -F "file=@sign.gif" http://localhost:8001/probe
```

## Settings (environment variables)

- `MEDIA_MAX_INPUT_MB` (default `50`): maximum input size.
- `MEDIA_COMMAND_TIMEOUT` (default `90`): seconds before an ffmpeg command is killed.
- `MEDIA_MAX_CONCURRENT_JOBS` (default `2`): conversions running at the same time.
- `LOG_LEVEL` (default `INFO`; `DEBUG` logs the full commands).

## Code

- `app/main.py`: routes, temp directories (one per request, deleted after the response), size limit, concurrency.
- `app/ffmpeg.py`: the presets (`build_commands`) and the subprocess helpers.

Run outside Docker: `uvicorn app.main:app --port 8001` from `media/`, with ffmpeg (built with libvpx, libx264 and libwebp) and gifsicle on the `PATH`.
