from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from services.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

@router.get("/personalized")
def get_personalized_recommendations(
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    """Get personalized financial recommendations based on spending patterns and goals"""
    service = RecommendationService(db)
    return service.get_personalized_recommendations(user_id)