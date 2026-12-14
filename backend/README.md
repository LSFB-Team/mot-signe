# MOSI backend

See [../doc/backend.md](../doc/backend.md).

Quick start on the host (with the other services running, `docker compose -f compose.yml -f compose.dev.yml --profile database up`):

```sh
cp .env.example .env
uvicorn app.main:app --reload
```
