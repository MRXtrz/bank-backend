from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from uuid import UUID
from decimal import Decimal

from crud.base import CRUDBase
from models.account import Account
from schemas.account import AccountCreate, AccountUpdate
import random
import string

class CRUDAccount(CRUDBase[Account, AccountCreate, AccountUpdate]):
    async def get_by_user_id(self, db: AsyncSession, user_id: UUID) -> List[Account]:
        result = await db.execute(
            select(Account).filter(Account.user_id == user_id, Account.is_active == True)
        )
        return result.scalars().all()

    async def get_by_account_number(self, db: AsyncSession, account_number: str) -> Optional[Account]:
        result = await db.execute(select(Account).filter(Account.account_number == account_number))
        return result.scalar_one_or_none()

    def generate_account_number(self) -> str:
        return ''.join(random.choices(string.digits, k=16))

    async def create(self, db: AsyncSession, *, obj_in: AccountCreate) -> Account:
        db_obj = Account(
            account_number=self.generate_account_number(),
            account_name=obj_in.account_name,
            account_type=obj_in.account_type,
            currency=obj_in.currency,
            user_id=obj_in.user_id
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update_balance(self, db: AsyncSession, account_id: UUID, amount: Decimal) -> Account:
        account = await self.get(db, account_id)
        account.balance += amount
        db.add(account)
        await db.commit()
        await db.refresh(account)
        return account

account = CRUDAccount(Account)