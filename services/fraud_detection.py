from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timedelta
from typing import List
from decimal import Decimal

from models.transaction import Transaction
from crud.transaction import transaction as transaction_crud

class FraudDetectionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def check_suspicious_activity(self, user_id: str, amount: Decimal, transaction_type: str) -> bool:
        if amount > Decimal('1000000'):
            return True
        recent_transactions = await self.get_recent_transactions(user_id)
        if len(recent_transactions) > 10:  
            return True
        if await self.is_unusual_pattern(user_id, amount, transaction_type):
            return True

        return False

    async def get_recent_transactions(self, user_id: str) -> List[Transaction]:
        one_hour_ago = datetime.utcnow() - timedelta(hours=1)
        return []

    async def is_unusual_pattern(self, user_id: str, amount: Decimal, transaction_type: str) -> bool:
        return False