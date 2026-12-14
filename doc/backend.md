# Backend

The backend is a [FastAPI](https://fastapi.tiangolo.com/) REST API (`backend/app`) used by the web interface and the browser extension. It relies on:

- **PostgreSQL** (`database/`): all the data. The schema and initial data are in `database/scripts` (run on the first start, when `database/data` is empty).
- **Meilisearch** + **meilisync** (`meilisearch/`): fuzzy search on words. The index is not persisted: meilisync rebuilds it from the `words` table at startup, then follows the changes.
- **Media service** (`media/`): every ffmpeg conversion (uploads normalized to WebM, downloads as MP4/GIF/WebP). See `media/README.md`.
- **SMTP server**: account validation and password reset emails. In development, [Mailpit](https://mailpit.axllent.org/) catches them.

## Run locally

Configuration:
1. `cp .env.example .env` at the root. For development, set `FRONTEND_URL=http://localhost:5173` (links in emails) and `DEBUG=true`.
2. Create `deploy_config/secrets/{db_password,meili_master_key,secret_key,mail_password}.txt` (one value per file). `mail_password.txt` may be empty in development.

Whole stack in Docker (dev overrides: Mailpit, media service exposed):

```sh
docker compose -f compose.yml -f compose.dev.yml --profile backend up --build
```

| URL | Service |
|-----|---------|
| http://localhost:8000/docs | API (Swagger) |
| http://localhost:8025 | Mailpit: every email sent by the backend |
| http://localhost:8001/docs | Media service |

The first start initializes the database from the SQL scripts (it takes a while; the backend waits for it).

### Backend on the host (hot reload)

Start everything except the backend with `--profile database`, then:

```sh
conda create -n mosi-backend -c conda-forge --override-channels python=3.13
conda activate mosi-backend
pip install -r backend/requirements.txt
cd backend
cp .env.example .env   # host values: 127.0.0.1, Mailpit on port 1025, media on 8001
uvicorn app.main:app --reload
```

## Code layout (`backend/app`)

- `main.py`: app, CORS, startup checks (the database and Meilisearch are required; mail and media only log a warning), fallback error handlers mapping domain exceptions to HTTP statuses.
- `config.py`: settings from the environment / `.env`. Every secret `X` can be given as a file through `X_FILE` (Docker secrets).
- `controllers/`: routes. They translate domain exceptions (`exceptions/`) to HTTP errors.
- `services/`: business logic and database queries.
- `models/` (SQLAlchemy) and `schemas/` (Pydantic). Other users are always exposed through `PublicUserSchema` (no email). A lexicon's `invitation_code` is only returned to its administrators.
- `video_storage.py`: the only module that knows where video files are (`static/videos/`). Uploads go to `uploads/<entry id>.webm`; converted downloads are cached in `converted/`.
- `media_client.py`: HTTP client of the media service.
- `mail_engine.py` / `services/mail_service.py`: SMTP (`MAIL_SECURITY`: `ssl`, `starttls` or `none`) and email contents.
- `macro_tasks/`: maintenance scripts, run from `backend/` with `python -m app.macro_tasks.<name>`: check missing videos, precompute GIFs, import a lexicon from JSON.

## Videos

- Upload (`POST /lexicons/upload`): extension, MIME type (parameters such as `;codecs=vp9` are ignored) and size (5 MB) are checked; the media service re-encodes the video to WebM VP9 (max 720p, no audio); the entry is stored with `mime_type = video/webm`.
- Download (`GET /lexicon-entries/{id}/download/{ext}`): the original file if it already is in that format, otherwise the cached conversion, otherwise a conversion by the media service (written atomically to the cache).
- Deleting an entry deletes its uploaded file and its conversions (imported corpora are never deleted).

## Known limitations / next steps

- Videos are served by a public static mount (`/static/videos`), including `uploads/` and `converted/`: entries of private lexicons are reachable by anyone who knows the file name. Delivery should go through an authenticated route (`video_storage` is the place to change).
- `video_filename` is a local path; it should also accept URLs.
- Import / export of lexicon entries from/to other apps (the `create_lexicon_from_csv` macro task is a starting point).
- `python-jose` is unmaintained: move to `PyJWT`.
- Sorting search results by lexicon or author joins one row per lexicon/author, which can break pagination.
- `POST /users/reset_password/send` answers 404 for unknown emails, which reveals registered addresses.
- `PATCH /lexicon-entries/{id}/lexicons/{word_id}` is a legacy copy of the word update route, unused by the clients: remove it.
- No automated tests (the old ones targeted removed models and were deleted). The `tests/http` files can be used from an IDE.
