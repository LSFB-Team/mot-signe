import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError

from app import media_client
from app.config import settings
from app.database import engine
from app.exceptions import (
    InvalidVideoException,
    LexiconEntryNotFoundException,
    LexiconNotFoundException,
    MediaServiceUnavailableException,
    UnauthorizedLexiconOperationException,
    UserNotFoundException,
    WordNotFoundException,
)
from app.mail_engine import check_smtp_connection
from app.search_engine import meilisearch_client

from app.controllers import (
    auth_controller,
    users_controller,
    lexicon_controller,
    lexicon_entries_controller,
)


logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application startup: checking service connections...")
    # Mandatory services: the API is useless without them.
    try:
        async with engine.connect():
            logger.info("Database connection successful.")
        if not meilisearch_client.is_healthy():
            raise ConnectionError("Meilisearch is not healthy")
        logger.info("Meilisearch connection successful.")
    except Exception as e:
        raise ConnectionError(f"A service connection failed: {e}") from e

    # Optional services: only some features depend on them.
    try:
        await check_smtp_connection()
        logger.info("Mail server connection successful.")
    except Exception as e:
        logger.warning(
            "Mail server %s:%s unreachable (%r): emails won't be sent.",
            settings.MAIL_HOST, settings.MAIL_PORT, e,
        )
    if await media_client.is_healthy():
        logger.info("Media service connection successful.")
    else:
        logger.warning(
            "Media service %s unreachable: uploads and downloads will fail.",
            settings.MEDIA_SERVICE_URL,
        )

    yield


app = FastAPI(
    title="MOSI - Website",
    description="The website and the API underneath the 'MOSI' website and browser extension.",
    debug=settings.DEBUG,
    lifespan=lifespan,
)

# noinspection PyTypeChecker
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Fallback error handlers ---
# Controllers map the domain exceptions to HTTP statuses themselves. These
# handlers only catch the ones that escape (otherwise: a 500 error).

def _error_handler(status_code: int, default_detail: str):
    async def handler(request: Request, exc: Exception) -> JSONResponse:
        detail = getattr(exc, "message", None) or default_detail
        return JSONResponse(status_code=status_code, content={"detail": detail})

    return handler


for exception_class in (
    LexiconNotFoundException,
    LexiconEntryNotFoundException,
    WordNotFoundException,
    UserNotFoundException,
):
    app.add_exception_handler(exception_class, _error_handler(status.HTTP_404_NOT_FOUND, "Not found."))
app.add_exception_handler(
    UnauthorizedLexiconOperationException,
    _error_handler(status.HTTP_403_FORBIDDEN, "You are not authorized to perform this operation."),
)
app.add_exception_handler(InvalidVideoException, _error_handler(status.HTTP_400_BAD_REQUEST, "Invalid video file."))
app.add_exception_handler(
    MediaServiceUnavailableException,
    _error_handler(status.HTTP_503_SERVICE_UNAVAILABLE, "The video service is unavailable."),
)


@app.exception_handler(IntegrityError)
async def integrity_error_handler(request: Request, exc: IntegrityError) -> JSONResponse:
    # E.g. sharing an entry twice in the same lexicon.
    logger.info("Integrity error on %s %s: %s", request.method, request.url.path, exc.orig)
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "This operation conflicts with existing data."},
    )


app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(auth_controller.router)
app.include_router(users_controller.router)
app.include_router(lexicon_controller.router)
app.include_router(lexicon_entries_controller.router)
