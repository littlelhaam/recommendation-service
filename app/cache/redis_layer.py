import os
import redis.asyncio as redis

_redis_client = None

async def init_redis():
    global _redis_client
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    _redis_client = redis.from_url(redis_url, decode_responses=True)

async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.close()

class RedisCache:
    def __init__(self, client):
        self.client = client

    async def get(self, key: str):
        return await self.client.get(key)

    async def set(self, key: str, value: str, ttl: int = 600):
        await self.client.set(key, value, ex=ttl)

    async def delete_pattern(self, pattern: str):
        keys = await self.client.keys(pattern)
        if keys:
            await self.client.delete(*keys)

def get_cache():
    return RedisCache(_redis_client)