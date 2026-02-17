from fastapi import FastAPI
from app.api.handlers import router
from app.repositories.data_access import init_db, close_db
from app.cache.redis_layer import init_redis, close_redis

app = FastAPI(title="Recommendation Service")

@app.on_event("startup")
async def startup():
    await init_db()
    await init_redis()

@app.on_event("shutdown")
async def shutdown():
    await close_db()
    await close_redis()

app.include_router(router)