from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from services.forecast_service import ForecastService
from typing import Optional

router = APIRouter(prefix="/forecast", tags=["Forecasting"])

@router.get("/monthly-expenses")
def forecast_monthly_expenses(
    user_id: int = Query(..., description="User ID"),
    months_ahead: Optional[int] = Query(3, description="Number of months to forecast"),
    db: Session = Depends(get_db)
):
    """Forecast expenses for upcoming months"""
    service = ForecastService(db)
    return service.forecast_monthly_expenses(user_id, months_ahead)

@router.get("/category-expenses")
def forecast_category_expenses(
    user_id: int = Query(..., description="User ID"),
    category: str = Query(..., description="Category to forecast"),
    months_ahead: Optional[int] = Query(3, description="Number of months to forecast"),
    db: Session = Depends(get_db)
):
    """Forecast expenses for a specific category"""
    service = ForecastService(db)
    return service.forecast_category_expenses(user_id, category, months_ahead)

@router.get("/budget-performance")
def forecast_budget_performance(
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    """Forecast how current budgets will perform for the rest of the month"""
    service = ForecastService(db)
    return service.forecast_budget_performance(user_id)

@router.get("/savings-goal")
def predict_savings_goal(
    user_id: int = Query(..., description="User ID"),
    target_amount: float = Query(..., description="Target savings amount"),
    months: int = Query(..., description="Number of months to reach the goal"),
    db: Session = Depends(get_db)
):
    """Calculate monthly savings needed to reach a financial goal"""
    service = ForecastService(db)
    return service.predict_savings_goal(user_id, target_amount, months)