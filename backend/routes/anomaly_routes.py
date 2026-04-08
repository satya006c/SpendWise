from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from services.anomaly_service import AnomalyService
from typing import Optional

router = APIRouter(prefix="/anomalies", tags=["Anomaly Detection"])

@router.get("/unusual-transactions")
def detect_unusual_transactions(
    user_id: int = Query(..., description="User ID"),
    days: Optional[int] = Query(30, description="Number of days to analyze"),
    db: Session = Depends(get_db)
):
    """Detect transactions that are unusual compared to spending patterns"""
    service = AnomalyService(db)
    return service.detect_unusual_transactions(user_id, days)

@router.get("/budget-alerts")
def get_budget_alerts(
    user_id: int = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    """Check for budget alerts and warnings"""
    service = AnomalyService(db)
    return service.detect_budget_alerts(user_id)

@router.get("/spending-spikes")
def detect_spending_spikes(
    user_id: int = Query(..., description="User ID"),
    days: Optional[int] = Query(7, description="Period length in days to compare"),
    db: Session = Depends(get_db)
):
    """Detect sudden increases in spending compared to previous periods"""
    service = AnomalyService(db)
    return service.detect_spending_spikes(user_id, days)