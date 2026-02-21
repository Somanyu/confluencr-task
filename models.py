import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Numeric
from database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    transaction_id = Column(String, unique=True, nullable=False)
    source_account = Column(String)
    destination_account = Column(String)
    amount = Column(Numeric)
    currency = Column(String)
    status = Column(String)
    created_at = Column(DateTime, default=datetime.now())
    processed_at = Column(DateTime, nullable=True)