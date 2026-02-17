import os
import asyncpg

_pool = None

async def init_db():
    global _pool
    _pool = await asyncpg.create_pool(
        os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/recommendations"),
        min_size=5, max_size=20
    )

async def close_db():
    global _pool
    if _pool: await _pool.close()

class Repository:
    def __init__(self, pool):
        self.pool = pool

    async def get_user(self, user_id: int):
        query = "SELECT id, age, country, subscription_type FROM users WHERE id = $1"
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(query, user_id)

    async def get_watch_history(self, user_id: int):
        query = """
            SELECT c.id, c.genre, uwh.watched_at 
            FROM user_watch_history uwh
            JOIN content c ON uwh.content_id = c.id
            WHERE uwh.user_id = $1
            ORDER BY uwh.watched_at DESC LIMIT 50
        """
        async with self.pool.acquire() as conn:
            return await conn.fetch(query, user_id)

    async def get_unwatched_candidates(self, user_id: int, limit: int = 100):
        query = """
            SELECT id, title, genre, popularity_score, created_at
            FROM content
            WHERE id NOT IN (SELECT content_id FROM user_watch_history WHERE user_id = $1)
            ORDER BY popularity_score DESC LIMIT $2
        """
        async with self.pool.acquire() as conn:
            return await conn.fetch(query, user_id, limit)

    async def get_users_for_batch(self, offset: int, limit: int):
        query = "SELECT id FROM users ORDER BY id LIMIT $1 OFFSET $2"
        async with self.pool.acquire() as conn:
            rows = await conn.fetch(query, limit, offset)
            return [row['id'] for row in rows]
            
    async def get_total_users(self):
        async with self.pool.acquire() as conn:
            return await conn.fetchval("SELECT COUNT(*) FROM users")

def get_repository():
    return Repository(_pool)