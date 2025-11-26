from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from uuid import UUID
from decimal import Decimal
from datetime import datetime, timedelta
import random
import string

from crud.base import CRUDBase
from models.loan import Loan
from schemas.loan import LoanCreate, LoanUpdate

class CRUDLoan(CRUDBase[Loan, LoanCreate, LoanUpdate]):
    async def get_by_user_id(self, db: AsyncSession, user_id: UUID) -> List[Loan]:
        result = await db.execute(
            select(Loan).filter(Loan.user_id == user_id).order_by(Loan.issued_date.desc())
        )
        return result.scalars().all()

    def generate_loan_number(self) -> str:
        return f"LN{''.join(random.choices(string.digits, k=10))}"

    def calculate_monthly_payment(
        self, 
        amount: Decimal, 
        interest_rate: Decimal, 
        term_months: int
    ) -> Decimal:
        monthly_rate = interest_rate / 100 / 12
        factor = (1 + monthly_rate) ** term_months
        monthly_payment = amount * (monthly_rate * factor) / (factor - 1)
        return round(monthly_payment, 2)

    async def create(self, db: AsyncSession, *, obj_in: LoanCreate) -> Loan:
        monthly_payment = self.calculate_monthly_payment(
            obj_in.amount, obj_in.interest_rate, obj_in.term_months
        )
        
        due_date = datetime.utcnow() + timedelta(days=obj_in.term_months * 30)
        
        db_obj = Loan(
            user_id=obj_in.user_id,
            loan_number=self.generate_loan_number(),
            loan_type=obj_in.loan_type,
            amount=obj_in.amount,
            interest_rate=obj_in.interest_rate,
            term_months=obj_in.term_months,
            monthly_payment=monthly_payment,
            remaining_balance=obj_in.amount,
            due_date=due_date
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def make_payment(
        self, 
        db: AsyncSession, 
        loan_id: UUID, 
        amount: Decimal
    ) -> Loan:
        loan = await self.get(db, loan_id)
        if not loan:
            raise ValueError("Loan not found")
        
        if amount < loan.monthly_payment:
            raise ValueError("Payment amount is less than required monthly payment")
        monthly_interest = loan.remaining_balance * (loan.interest_rate / 100 / 12)
        principal_payment = amount - monthly_interest
        
        loan.remaining_balance -= principal_payment
        
        if loan.remaining_balance <= 0:
            loan.remaining_balance = Decimal('0')
            loan.status = "paid"
        
        db.add(loan)
        await db.commit()
        await db.refresh(loan)
        return loan

    async def get_active_loans(self, db: AsyncSession, user_id: UUID) -> List[Loan]:
        result = await db.execute(
            select(Loan).filter(
                Loan.user_id == user_id,
                Loan.status == "active"
            )
        )
        return result.scalars().all()

    async def get_overdue_loans(self, db: AsyncSession) -> List[Loan]:
        result = await db.execute(
            select(Loan).filter(
                Loan.due_date < datetime.utcnow(),
                Loan.status == "active",
                Loan.remaining_balance > 0
            )
        )
        return result.scalars().all()

loan = CRUDLoan(Loan)