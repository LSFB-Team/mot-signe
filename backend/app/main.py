from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine
from app.search_engine import meilisearch_client
from app.mail_engine import check_smtp_connection

from app.controllers import (
    auth_controller,
    users_controller,
    lexicon_controller,
    lexicon_entries_controller,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Application startup: Checking service connections...")
    try:
        async with engine.connect():
            print("Database connection successful.")
        if not meilisearch_client.is_healthy():
            raise ConnectionError("MeiliSearch is not healthy")
        print("Meilisearch connection successful.")
        await check_smtp_connection()
        print("Mail server connection successful.")
    except Exception as e:
        raise ConnectionError(f"A service connection failed: {e}") from e

    yield


app = FastAPI(
    title="MOSI - Website",
    description="The website and the API underneath the 'MOSI' website and browser extension.",
    debug=True,
    lifespan=lifespan,
)

origins = [
    "http://localhost:5173",    # Front Dev
    "http://127.0.0.1:5173",    # Front Dev
    "http://127.0.0.1",         # Front Dev
    "http://localhost",         # Front Dev
    "http://frontend",          # Front Dev (Docker)
    "https://mot-signe.be",
    "https://beta.mot-signe.be",
    "https://www.mot-signe.be",
    "chrome-extension://nmoebhgeagpimcmnloenckfkhphfaadg",
    "moz-extension://688ef0b0-0643-45bf-9a25-d4a043884d46",
]

# noinspection PyTypeChecker
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth_controller.router)
app.include_router(users_controller.router)
app.include_router(lexicon_controller.router)
app.include_router(lexicon_entries_controller.router)
