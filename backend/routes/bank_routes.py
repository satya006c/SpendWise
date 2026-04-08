from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from database import get_db
from services.bank_service import BankService
from schemas.bill_schema import BillResponse
from schemas.transaction_schema import TransactionResponse

class BankMessageImportRequest(BaseModel):
    user_id: int
    messages: List[str]

router = APIRouter(prefix="/bank", tags=["Bank Import"])

@router.post("/import-messages")
def import_bank_messages(request: BankMessageImportRequest, db: Session = Depends(get_db)):
    if not request.messages:
        raise HTTPException(status_code=400, detail="No bank messages provided")

    service = BankService(db)
    result = service.import_messages(request.user_id, request.messages)
    return {
        "transactions": result["transactions"],
        "bills": result["bills"]
    }

@router.get("/bills", response_model=List[BillResponse])
def get_bills(user_id: int, db: Session = Depends(get_db)):
    from models.bill import Bill
    bills = db.query(Bill).filter(Bill.user_id == user_id).all()
    return bills
