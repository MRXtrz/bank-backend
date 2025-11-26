# services/payment.py
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from uuid import UUID
from decimal import Decimal
import random
import string

from models.account import Account
from models.transaction import Transaction, TransactionStatus
from crud.account import account as account_crud
from crud.transaction import transaction as transaction_crud

class PaymentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def generate_reference_number(self) -> str:
        return ''.join(random.choices(string.digits, k=10))

    async def internal_transfer(
        self, 
        from_account_id: UUID, 
        to_account_number: str, 
        amount: Decimal, 
        description: str = ""
    ) -> Transaction:
        from_account = await account_crud.get(self.db, from_account_id)
        to_account = await account_crud.get_by_account_number(self.db, to_account_number)

        if not from_account or not to_account:
            raise ValueError("One or both accounts not found")

        if from_account.balance < amount:
            raise ValueError("Insufficient funds")

        transaction_data = {
            "from_account_id": from_account_id,
            "to_account_id": to_account.id,
            "amount": amount,
            "currency": from_account.currency,
            "transaction_type": "internal_transfer",
            "description": description,
            "reference_number": self.generate_reference_number(),
            "status": TransactionStatus.PENDING.value
        }

        transaction = await transaction_crud.create(self.db, obj_in=transaction_data)

        try:
            await account_crud.update_balance(self.db, from_account_id, -amount)
            await account_crud.update_balance(self.db, to_account.id, amount)
            transaction.status = TransactionStatus.COMPLETED.value
            await self.db.commit()
            
        except Exception as e:
            await self.db.rollback()
            transaction.status = TransactionStatus.FAILED.value
            await self.db.commit()
            raise e

        return transaction

    async def utility_payment(
        self,
        from_account_id: UUID,
        service_provider: str,
        customer_account: str,
        amount: Decimal,
        period: str,
        description: str = ""
    ) -> Transaction:
        from_account = await account_crud.get(self.db, from_account_id)

        if not from_account:
            raise ValueError("Account not found")

        if from_account.balance < amount:
            raise ValueError("Insufficient funds")

        transaction_data = {
            "from_account_id": from_account_id,
            "to_account_id": None, 
            "amount": amount,
            "currency": from_account.currency,
            "transaction_type": "utility_payment",
            "payment_type": service_provider,
            "description": f"{service_provider} - {period} - {customer_account}",
            "reference_number": self.generate_reference_number(),
            "status": TransactionStatus.PENDING.value
        }

        transaction = await transaction_crud.create(self.db, obj_in=transaction_data)

        try:

            await account_crud.update_balance(self.db, from_account_id, -amount)

            transaction.status = TransactionStatus.COMPLETED.value
            await self.db.commit()
            
        except Exception as e:
            await self.db.rollback()
            transaction.status = TransactionStatus.FAILED.value
            await self.db.commit()
            raise e

        return transaction