from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey
from database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    amount = Column(Float, nullable=False)
    type = Column(String, nullable=False)  # income / expense
    category = Column(String, nullable=False)
    description = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    date = Column(Date, nullable=False)