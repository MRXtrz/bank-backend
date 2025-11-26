from sqlalchemy import Column, String, Boolean, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, timedelta
from core.database import Base

# Pydantic schemas
from pydantic import BaseModel as PydanticBaseModel
from typing import Optional
from uuid import UUID as UUIDType
from decimal import Decimal

class Card(Base):
    __tablename__ = "cards"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False)
    card_number = Column(String(16), unique=True, nullable=False, index=True)
    card_holder = Column(String(100), nullable=False)
    expiry_date = Column(String(5), nullable=False)  # MM/YY format
    cvv = Column(String(3), nullable=False)
    card_type = Column(String(20), default="debit")  # debit, credit
    is_active = Column(Boolean, default=True)
    is_blocked = Column(Boolean, default=False)
    daily_limit = Column(Numeric(15, 2), default=1000000)
    monthly_limit = Column(Numeric(15, 2), default=50000000)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    account = relationship("Account", back_populates="cards")

# Pydantic schemas for API
class CardBase(PydanticBaseModel):
    card_name: str

class CardCreate(PydanticBaseModel):
    account_id: UUIDType
    card_type: str = "debit"

class CardResponse(PydanticBaseModel):
    id: UUIDType
    card_number: str
    card_holder: str
    expiry_date: str
    card_type: str
    is_active: bool
    is_blocked: bool
    daily_limit: Decimal
    monthly_limit: Decimal
    
    class Config:
        from_attributes = True

class CardLimits(PydanticBaseModel):
    daily_limit: Optional[Decimal] = None
    monthly_limit: Optional[Decimal] = None
