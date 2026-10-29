import meilisearch

from app.config import settings


meilisearch_client = meilisearch.Client(
    url=settings.meilisearch_url,
    api_key=settings.MEILI_MASTER_KEY
)
