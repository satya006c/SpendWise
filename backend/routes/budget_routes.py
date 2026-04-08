from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.budget import Budget
from schemas.budget_schema import BudgetCreate, BudgetResponse
from typing import List

router = APIRouter(prefix="/budgets", tags=["Budgets"])

@router.post("/", response_model=BudgetResponse)
def add_budget(budget: BudgetCreate, user_id: int, db: Session = Depends(get_db)):
    new_budget = Budget(
        user_id=user_id,
        category=budget.category,
        monthly_limit=budget.monthly_limit,
        month=budget.month,
        year=budget.year
    )
    db.add(new_budget)
    db.commit()
    db.refresh(new_budget)
    return new_budget

@router.get("/", response_model=List[BudgetResponse])
def get_budgets(user_id: int, db: Session = Depends(get_db)):
    return db.query(Budget).filter(Budget.user_id == user_id).all()