from pydantic import BaseModel
from datetime import date
from typing import Optional

class TransactionCreate(BaseModel):
    amount: float
    type: str
    category: str
    description: Optional[str] = None
    payment_method: Optional[str] = None
    date: date

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    amount: float
    type: str
    category: str
    description: Optional[str] = None
    payment_method: Optional[str] = None
    date: date

    class Config:
        from_attributes = True