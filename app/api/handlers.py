from fastapi import APIRouter, Depends, Query, HTTPException
from app.services.recommendation import get_recommendation_service, RecommendationService

router = APIRouter()

@router.get("/users/{user_id}/recommendations")
async def get_user_recommendations(
    user_id: int,
    limit: int = Query(10, ge=1, le=50),
    service: RecommendationService = Depends(get_recommendation_service)
):
    try:
        return await service.get_single_recommendation(user_id, limit)
    except ValueError as e:
        raise HTTPException(status_code=404, detail={"error": "user_not_found", "message": str(e)})
    except Exception as e:
        if "Model inference failed" in str(e):
            raise HTTPException(status_code=503, detail={"error": "model_unavailable", "message": "Recommendation model is temporarily unavailable"})
        raise HTTPException(status_code=500, detail={"error": "internal_error", "message": "An unexpected error occurred"})

@router.get("/recommendations/batch")
async def get_batch_recommendations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    service: RecommendationService = Depends(get_recommendation_service)
):
    try:
        return await service.process_batch(page, limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))