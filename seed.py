import asyncio
import asyncpg
import random
import os
from datetime import datetime, timedelta

async def seed():
    conn = await asyncpg.connect(os.getenv("DATABASE_URL", "postgresql://user:password@localhost:5432/recommendations"))
    random.seed(42) # Deterministic Generate
    
    val = await conn.fetchval("SELECT COUNT(*) FROM users")
    if val > 0:
        print("Database already seeded")
        await conn.close()
        return

    countries = ['US', 'GB', 'CA', 'AU', 'DE', 'TH']
    subscription_types = ['free', 'basic', 'premium']
    genres = ['action', 'drama', 'comedy', 'thriller', 'documentary']

    # 1. Seed Users (20 users)
    users_data = [(random.randint(18, 65), random.choice(countries), random.choices(subscription_types, weights=[0.5, 0.3, 0.2])[0]) for _ in range(20)]
    await conn.executemany("INSERT INTO users (age, country, subscription_type) VALUES ($1, $2, $3)", users_data)

    # 2. Seed Content (50 items)
    content_data = [(f"Content {i}", random.choice(genres), round(random.uniform(0.1, 1.0), 4)) for i in range(50)]
    await conn.executemany("INSERT INTO content (title, genre, popularity_score) VALUES ($1, $2, $3)", content_data)

    # 3. Seed Watch History (200 records)
    history_data = []
    now = datetime.utcnow()
    for _ in range(200):
        history_data.append((random.randint(1, 20), random.randint(1, 50), now - timedelta(days=random.randint(0, 365))))
    
    for uid, cid, wat in history_data:
        try:
            await conn.execute("INSERT INTO user_watch_history (user_id, content_id, watched_at) VALUES ($1, $2, $3)", uid, cid, wat)
        except Exception: pass

    print("Seeding completed successfully!")
    await conn.close()

if __name__ == "__main__":
    asyncio.run(seed())