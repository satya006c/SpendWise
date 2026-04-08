from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from services.analytics_service import AnalyticsService
from typing import Optional

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/monthly-summary")
def get_monthly_summary(
    user_id: int = Query(..., description="User ID"),
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month (1-12)"),
    db: Session = Depends(get_db)
):
    """Get income, expenses, and balance for a specific month"""
    service = AnalyticsService(db)
    return service.get_monthly_summary(user_id, year, month)

@router.get("/category-spending")
def get_category_spending(
    user_id: int = Query(..., description="User ID"),
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month (1-12)"),
    db: Session = Depends(get_db)
):
    """Get spending breakdown by category for a specific month"""
    service = AnalyticsService(db)
    return service.get_category_spending(user_id, year, month)

@router.get("/yearly-trends")
def get_yearly_trends(
    user_id: int = Query(..., description="User ID"),
    year: int = Query(..., description="Year"),
    db: Session = Depends(get_db)
):
    """Get monthly financial trends for the entire year"""
    service = AnalyticsService(db)
    return service.get_yearly_trends(user_id, year)

@router.get("/top-categories")
def get_top_spending_categories(
    user_id: int = Query(..., description="User ID"),
    limit: Optional[int] = Query(5, description="Number of top categories to return"),
    db: Session = Depends(get_db)
):
    """Get top spending categories for the current year"""
    service = AnalyticsService(db)
    return service.get_top_spending_categories(user_id, limit)

@router.get("/budget-vs-actual")
def get_budget_vs_actual(
    user_id: int = Query(..., description="User ID"),
    year: int = Query(..., description="Year"),
    month: int = Query(..., description="Month (1-12)"),
    db: Session = Depends(get_db)
):
    """Compare budget limits with actual spending"""
    service = AnalyticsService(db)
    return service.get_budget_vs_actual(user_id, year, month)

@router.get("/health-score")
def get_financial_health_score(
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    """Get financial health score and metrics"""
    service = AnalyticsService(db)
    return service.get_financial_health_score(user_id)