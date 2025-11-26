# schemas/transaction.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from decimal import Decimal

class TransactionBase(BaseModel):
    amount: Decimal
    currency: str = "KZT"
    description: Optional[str] = None

class InternalTransfer(TransactionBase):
    from_account_id: UUID
    to_account_number: str

class ExternalTransfer(TransactionBase):
    from_account_id: UUID
    to_bank_code: str
    to_account_number: str
    to_account_name: str

class UtilityPayment(TransactionBase):
    from_account_id: UUID
    service_provider: str 
    customer_account: str 
    period: str

class TransactionResponse(BaseModel):
    id: UUID
    amount: Decimal
    currency: str
    transaction_type: str
    status: str
    description: Optional[str]
    reference_number: str
    created_at: datetime
    
    class Config:
        from_attributes = True