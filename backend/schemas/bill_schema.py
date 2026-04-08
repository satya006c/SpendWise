from pydantic import BaseModel
from datetime import date
from typing import Optional

class BillCreate(BaseModel):
    name: str
    amount: float
    category: Optional[str] = None
    due_date: Optional[date] = None
    next_due_date: Optional[date] = None
    description: Optional[str] = None

class BillResponse(BaseModel):
    id: int
    user_id: int
    name: str
    amount: float
    category: Optional[str] = None
    due_date: Optional[date] = None
    last_paid_date: Optional[date] = None
    next_due_date: Optional[date] = None
    status: str
    description: Optional[str] = None

    class Config:
        from_attributes = True