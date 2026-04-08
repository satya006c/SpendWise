from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from database import Base

class Bill(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String, nullable=True)
    due_date = Column(Date, nullable=True)
    last_paid_date = Column(Date, nullable=True)
    next_due_date = Column(Date, nullable=True)
    status = Column(String, nullable=False, default="pending")
    description = Column(String, nullable=True)