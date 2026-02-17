import asyncio
from datetime import datetime, timezone
import json
from app.repositories.data_access import get_repository, Repository
from app.cache.redis_layer import get_cache, RedisCache
from app.ml.model_client import get_model_client, ModelClient

class RecommendationService:
    def __init__(self, repo: Repository, cache: RedisCache, model: ModelClient):
        self.repo = repo
        self.cache = cache
        self.model = model
        self.semaphore = asyncio.Semaphore(15) # Bounded worker pool for batch

    async def get_single_recommendation(self, user_id: int, limit: int):
        cache_key = f"rec:user:{user_id}:limit:{limit}"
        
        # 1. Cache Check
        cached = await self.cache.get(cache_key)
        if cached:
            data = json.loads(cached)
            return {
                "user_id": user_id,
                "recommendations": data,
                "metadata": {"cache_hit": True, "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "total_count": len(data)}
            }

        # 2. Cache Miss - Fetch Data
        user = await self.repo.get_user(user_id)
        if not user:
            raise ValueError(f"User with ID {user_id} does not exist")

        watch_history = await self.repo.get_watch_history(user_id)
        candidates = await self.repo.get_unwatched_candidates(user_id, limit=100)

        # 3. Model Inference
        scored_items = await self.model.simulate_scoring(user, watch_history, candidates)
        top_n = scored_items[:limit]

        # 4. Cache Store (10 minutes TTL)
        await self.cache.set(cache_key, json.dumps(top_n), ttl=600)
        
        return {
            "user_id": user_id,
            "recommendations": top_n,
            "metadata": {"cache_hit": False, "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "total_count": len(top_n)}
        }

    async def _process_user_task(self, user_id: int, limit: int):
        async with self.semaphore:
            try:
                result = await self.get_single_recommendation(user_id, 10) # Fixed limit for batch
                return {"user_id": user_id, "recommendations": result["recommendations"], "status": "success"}
            except Exception as e:
                return {"user_id": user_id, "status": "failed", "error": "model_inference_error", "message": str(e)}

    async def process_batch(self, page: int, limit: int):
        start_time = datetime.now()
        offset = (page - 1) * limit
        user_ids = await self.repo.get_users_for_batch(offset, limit)
        total_users = await self.repo.get_total_users()
        
        # Concurrent Processing
        tasks = [self._process_user_task(uid, 10) for uid in user_ids]
        results = await asyncio.gather(*tasks)

        success_count = sum(1 for r in results if r["status"] == "success")
        
        return {
            "page": page,
            "limit": limit,
            "total_users": total_users,
            "results": results,
            "summary": {
                "success_count": success_count,
                "failed_count": len(results) - success_count,
                "processing_time_ms": int((datetime.now() - start_time).total_seconds() * 1000)
            },
            "metadata": {"generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        }

def get_recommendation_service():
    return RecommendationService(get_repository(), get_cache(), get_model_client())