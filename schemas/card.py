
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from decimal import Decimal

class CardBase(BaseModel):
    card_name: str

class CardCreate(BaseModel):
    account_id: UUID
    card_type: str = "debit"

class CardUpdate(BaseModel):
    card_name: Optional[str] = None
    card_type: Optional[str] = None
    is_active: Optional[bool] = None
    is_blocked: Optional[bool] = None
    daily_limit: Optional[Decimal] = None
    monthly_limit: Optional[Decimal] = None

class CardResponse(BaseModel):
    id: UUID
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

class CardLimits(BaseModel):
    daily_limit: Optional[Decimal] = None
    monthly_limit: Optional[Decimal] = None