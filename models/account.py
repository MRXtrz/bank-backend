from sqlalchemy import Column, String, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from core.database import Base

class Account(Base):
    __tablename__ = "accounts"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    account_number = Column(String(20), unique=True, nullable=False, index=True)
    account_name = Column(String(100))
    balance = Column(Numeric(15, 2), default=0)
    currency = Column(String(3), default="KZT")
    account_type = Column(String(20)) 
    is_active = Column(Boolean, default=True)
    opened_date = Column(DateTime, default=datetime.utcnow)
    closed_date = Column(DateTime, nullable=True)
    
    user = relationship("User", back_populates="accounts")
    transactions_sent = relationship("Transaction", foreign_keys="Transaction.from_account_id", back_populates="from_account")
    transactions_received = relationship("Transaction", foreign_keys="Transaction.to_account_id", back_populates="to_account")
    cards = relationship("Card", back_populates="account")