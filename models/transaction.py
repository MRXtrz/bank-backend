from sqlalchemy import Column, String, DateTime, Numeric, ForeignKey, Text, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime
from decimal import Decimal
import enum
from core.database import Base

# Pydantic schemas
from pydantic import BaseModel as PydanticBaseModel
from typing import Optional
from uuid import UUID as UUIDType

class TransactionType(str, enum.Enum):
    INTERNAL_TRANSFER = "internal_transfer"
    EXTERNAL_TRANSFER = "external_transfer"
    UTILITY_PAYMENT = "utility_payment"
    CARD_PAYMENT = "card_payment"
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"

class TransactionStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    from_account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=True)
    to_account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=True)
    amount = Column(Numeric(15, 2), nullable=False)
    currency = Column(String(3), default="KZT")
    transaction_type = Column(String(50), nullable=False)
    status = Column(String(20), default="pending")
    description = Column(Text, nullable=True)
    reference_number = Column(String(50), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    from_account = relationship("Account", foreign_keys=[from_account_id], back_populates="transactions_sent")
    to_account = relationship("Account", foreign_keys=[to_account_id], back_populates="transactions_received")

# Pydantic schemas for API
class TransactionBase(PydanticBaseModel):
    amount: Decimal
    currency: str = "KZT"
    description: Optional[str] = None

class InternalTransfer(TransactionBase):
    from_account_id: UUIDType
    to_account_number: str

class ExternalTransfer(TransactionBase):
    from_account_id: UUIDType
    to_bank_code: str
    to_account_number: str
    to_account_name: str

class UtilityPayment(TransactionBase):
    from_account_id: UUIDType
    service_provider: str
    customer_account: str
    period: str

class TransactionResponse(PydanticBaseModel):
    id: UUIDType
    amount: Decimal
    currency: str
    transaction_type: str
    status: str
    description: Optional[str]
    reference_number: str
    created_at: datetime
    
    class Config:
        from_attributes = True
