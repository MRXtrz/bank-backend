from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from decimal import Decimal

class AccountBase(BaseModel):
    account_name: str
    account_type: str
    currency: str = "KZT"

class AccountCreate(AccountBase):
    user_id: Optional[UUID] = None

class AccountResponse(AccountBase):
    id: UUID
    account_number: str
    balance: Decimal
    is_active: bool
    opened_date: datetime
    
    class Config:
        from_attributes = True

class AccountUpdate(BaseModel):
    account_name: Optional[str] = None
    is_active: Optional[bool] = None