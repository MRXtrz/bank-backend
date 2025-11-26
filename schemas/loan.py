from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID
from decimal import Decimal

class LoanBase(BaseModel):
    loan_type: str
    amount: Decimal
    interest_rate: Decimal
    term_months: int

class LoanCreate(LoanBase):
    user_id: UUID

class LoanUpdate(BaseModel):
    status: Optional[str] = None
    remaining_balance: Optional[Decimal] = None

class LoanResponse(LoanBase):
    id: UUID
    loan_number: str
    monthly_payment: Decimal
    remaining_balance: Decimal
    status: str
    issued_date: datetime
    due_date: datetime
    
    class Config:
        from_attributes = True

class LoanPayment(BaseModel):
    loan_id: UUID
    amount: Decimal
    from_account_id: UUID