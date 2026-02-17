import random
import asyncio
from datetime import datetime, timezone

class ModelClient:
    async def simulate_scoring(self, user, watch_history, candidates):
        # Realistic Latency (30-50ms)
        await asyncio.sleep(random.randint(30, 50) / 1000.0)
        
        # Failure Simulation (1.5%)
        if random.random() < 0.015:
            raise Exception("Model inference failed")

        # Step 1: Calculate Genre Preferences
        genre_counts = {}
        for item in watch_history:
            genre_counts[item['genre']] = genre_counts.get(item['genre'], 0) + 1
            
        total_watches = sum(genre_counts.values())
        genre_prefs = {g: c / total_watches for g, c in genre_counts.items()} if total_watches > 0 else {}

        scored_candidates = []
        now = datetime.now(timezone.utc)

        # Step 2 & 3: Compute Score
        for content in candidates:
            # Base & Genre
            pop_comp = content['popularity_score'] * 0.4
            genre_boost = genre_prefs.get(content['genre'], 0.1) * 0.35
            
            # Recency
            created_at = content['created_at'].replace(tzinfo=timezone.utc)
            days_since = max(0, (now - created_at).days)
            recency_comp = (1.0 / (1.0 + days_since / 365.0)) * 0.15
            
            # Exploration
            noise = random.uniform(-0.05, 0.05) * 0.1
            
            final_score = pop_comp + genre_boost + recency_comp + noise
            
            scored_candidates.append({
                "content_id": content['id'],
                "title": content['title'],
                "genre": content['genre'],
                "popularity_score": round(content['popularity_score'], 4),
                "score": round(final_score, 4)
            })

        scored_candidates.sort(key=lambda x: x['score'], reverse=True)
        return scored_candidates

def get_model_client():
    return ModelClient()