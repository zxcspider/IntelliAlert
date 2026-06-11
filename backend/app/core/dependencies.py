from elasticsearch import AsyncElasticsearch, Elasticsearch as SyncElasticsearch
from redis.asyncio import Redis
import redis as sync_redis
from app.core.config import settings

es_client: AsyncElasticsearch | None = None

async def get_es_client() -> AsyncElasticsearch:
    global es_client
    if es_client is None:
        es_client = AsyncElasticsearch(settings.elasticsearch_url)
    return es_client

redis_client: Redis | None = None

async def get_redis_client() -> Redis:
    global redis_client
    if redis_client is None:
        redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
    return redis_client

_sync_redis_client: sync_redis.Redis | None = None

def get_redis_client_sync() -> sync_redis.Redis:
    global _sync_redis_client
    if _sync_redis_client is None:
        _sync_redis_client = sync_redis.Redis.from_url(settings.redis_url, decode_responses=True)
    return _sync_redis_client

_sync_es_client: SyncElasticsearch | None = None

def get_es_client_sync() -> SyncElasticsearch:
    global _sync_es_client
    if _sync_es_client is None:
        _sync_es_client = SyncElasticsearch(settings.elasticsearch_url)
    return _sync_es_client