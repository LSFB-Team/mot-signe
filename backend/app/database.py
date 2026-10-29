from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.config import settings
# This line is necessary to load the SQLAlchemy models
# noinspection PyUnresolvedReferences
from app.models import Base


engine = create_async_engine(
    settings.database_url,
    pool_size=15,
    max_overflow=20
)

# noinspection PyTypeChecker
async_session_factory = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that provides a database session."""
    async with async_session_factory() as session:
        yield session
