from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from typing import List, Optional
from uuid import UUID
from decimal import Decimal
import random
import string

from crud.base import CRUDBase
from models.account import Account
from models.card import Card
from schemas.card import CardCreate, CardUpdate
from crud.user import user as user_crud

class CRUDCard(CRUDBase[Card, CardCreate, CardUpdate]):
    async def get_by_user_id(self, db: AsyncSession, user_id: UUID) -> List[Card]:
        result = await db.execute(
            select(Card)
            .join(Card.account)
            .filter(Account.user_id == user_id, Card.is_active == True)
            .options(joinedload(Card.account))
        )
        return result.scalars().all()

    async def get_by_account_id(self, db: AsyncSession, account_id: UUID) -> List[Card]:
        result = await db.execute(
            select(Card).filter(Card.account_id == account_id, Card.is_active == True)
        )
        return result.scalars().all()

    async def get_with_account(self, db: AsyncSession, card_id: UUID) -> Optional[Card]:
        result = await db.execute(
            select(Card)
            .options(joinedload(Card.account))
            .filter(Card.id == card_id)
        )
        return result.scalar_one_or_none()

    def generate_card_number(self) -> str:
        def luhn_checksum(card_number):
            def digits_of(n):
                return [int(d) for d in str(n)]
            digits = digits_of(card_number)
            odd_digits = digits[-1::-2]
            even_digits = digits[-2::-2]
            checksum = sum(odd_digits)
            for d in even_digits:
                checksum += sum(digits_of(d*2))
            return checksum % 10

        def calculate_luhn(partial_card_number):
            check_digit = luhn_checksum(int(partial_card_number) * 10)
            return check_digit if check_digit == 0 else 10 - check_digit
        card_number = '4'
        card_number += ''.join(random.choices(string.digits, k=14))
        check_digit = calculate_luhn(card_number)
        return card_number + str(check_digit)

    def generate_cvv(self) -> str:
        return ''.join(random.choices(string.digits, k=3))

    def generate_expiry_date(self, years: int = 3) -> str:
        from datetime import datetime
        current_date = datetime.utcnow()
        expiry_date = current_date.replace(year=current_date.year + years)
        return expiry_date.strftime('%m/%y')

    async def create(self, db: AsyncSession, *, obj_in: CardCreate) -> Card:
        from crud.account import account as account_crud
        account = await account_crud.get(db, obj_in.account_id)
        
        if not account:
            raise ValueError("Account not found")

        user = await user_crud.get(db, account.user_id)
        if user:
            card_holder = f"{user.first_name or ''} {user.last_name or ''}".strip() or user.phone
        else:
            card_holder = account.account_name or "Card Holder"

        db_obj = Card(
            account_id=obj_in.account_id,
            card_number=self.generate_card_number(),
            card_holder=card_holder,
            expiry_date=self.generate_expiry_date(),
            cvv=self.generate_cvv(),
            card_type=obj_in.card_type,
            daily_limit=Decimal('500000'),
            monthly_limit=Decimal('2000000')
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def update_limits(
        self, 
        db: AsyncSession, 
        card_id: UUID, 
        daily_limit: Decimal = None, 
        monthly_limit: Decimal = None
    ) -> Card:
        card = await self.get(db, card_id)
        update_data = {}
        if daily_limit is not None:
            update_data['daily_limit'] = daily_limit
        if monthly_limit is not None:
            update_data['monthly_limit'] = monthly_limit
        
        if update_data:
            card = await self.update(db, db_obj=card, obj_in=update_data)
        return card

    async def block_card(self, db: AsyncSession, card_id: UUID) -> Card:
        card = await self.get(db, card_id)
        card.is_blocked = True
        db.add(card)
        await db.commit()
        await db.refresh(card)
        return card

    async def unblock_card(self, db: AsyncSession, card_id: UUID) -> Card:
        card = await self.get(db, card_id)
        card.is_blocked = False
        db.add(card)
        await db.commit()
        await db.refresh(card)
        return card

    async def deactivate_card(self, db: AsyncSession, card_id: UUID) -> Card:
        card = await self.get(db, card_id)
        card.is_active = False
        db.add(card)
        await db.commit()
        await db.refresh(card)
        return card

card = CRUDCard(Card)