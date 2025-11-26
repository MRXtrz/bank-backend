from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import or_, and_
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta
from decimal import Decimal

from crud.base import CRUDBase
from models.transaction import Transaction, TransactionStatus, TransactionType
from schemas.transaction import TransactionBase
from models.account import Account

class CRUDTransaction(CRUDBase[Transaction, TransactionBase, TransactionBase]):
    async def get_by_account(
        self, 
        db: AsyncSession, 
        account_id: UUID,
        skip: int = 0, 
        limit: int = 100
    ) -> List[Transaction]:
        result = await db.execute(
            select(Transaction).filter(
                or_(
                    Transaction.from_account_id == account_id,
                    Transaction.to_account_id == account_id
                )
            ).order_by(Transaction.created_at.desc()).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_by_user(
        self,
        db: AsyncSession,
        user_id: UUID,
        skip: int = 0,
        limit: int = 100
    ) -> List[Transaction]:
        from crud.account import account as account_crud
        accounts = await account_crud.get_by_user_id(db, user_id)
        account_ids = [account.id for account in accounts]
        
        if not account_ids:
            return []
            
        result = await db.execute(
            select(Transaction).filter(
                or_(
                    Transaction.from_account_id.in_(account_ids),
                    Transaction.to_account_id.in_(account_ids)
                )
            ).order_by(Transaction.created_at.desc()).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def get_by_reference(
        self, 
        db: AsyncSession, 
        reference_number: str
    ) -> Optional[Transaction]:
        result = await db.execute(
            select(Transaction).filter(Transaction.reference_number == reference_number)
        )
        return result.scalar_one_or_none()

    async def create_with_reference(
        self, 
        db: AsyncSession, 
        *, 
        obj_in: Dict[str, Any]
    ) -> Transaction:
        import random
        import string
        
        while True:
            reference = ''.join(random.choices(string.digits, k=10))
            existing = await self.get_by_reference(db, reference)
            if not existing:
                break
        
        obj_in['reference_number'] = reference
        return await self.create(db, obj_in=obj_in)

    async def get_daily_stats(
        self,
        db: AsyncSession,
        account_id: UUID,
        date: datetime = None
    ) -> Dict[str, Any]:
        if date is None:
            date = datetime.utcnow().date()
        
        start_date = datetime.combine(date, datetime.min.time())
        end_date = datetime.combine(date, datetime.max.time())
        result = await db.execute(
            select(Transaction).filter(
                and_(
                    Transaction.from_account_id == account_id,
                    Transaction.created_at >= start_date,
                    Transaction.created_at <= end_date,
                    Transaction.status == TransactionStatus.COMPLETED.value
                )
            )
        )
        transactions = result.scalars().all()
        
        total_count = len(transactions)
        total_amount = sum(t.amount for t in transactions)
        
        return {
            "date": date,
            "total_transactions": total_count,
            "total_amount": total_amount,
            "average_amount": total_amount / total_count if total_count > 0 else 0
        }

    async def update_status(
        self,
        db: AsyncSession,
        transaction_id: UUID,
        status: TransactionStatus
    ) -> Transaction:
        transaction = await self.get(db, transaction_id)
        if transaction:
            transaction.status = status.value
            if status == TransactionStatus.COMPLETED:
                transaction.completed_at = datetime.utcnow()
            db.add(transaction)
            await db.commit()
            await db.refresh(transaction)
        return transaction

    async def get_failed_transactions(
        self,
        db: AsyncSession,
        account_id: UUID,
        days: int = 7
    ) -> List[Transaction]:
        start_date = datetime.utcnow() - timedelta(days=days)
        
        result = await db.execute(
            select(Transaction).filter(
                and_(
                    Transaction.from_account_id == account_id,
                    Transaction.status == TransactionStatus.FAILED.value,
                    Transaction.created_at >= start_date
                )
            ).order_by(Transaction.created_at.desc())
        )
        return result.scalars().all()

transaction = CRUDTransaction(Transaction)