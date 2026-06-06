import redis
from src.core.config import settings

def get_redis_client():
    return redis.from_url(settings.redis_url, decode_responses=True)

redis_client = get_redis_client()
