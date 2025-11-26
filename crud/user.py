from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import Optional
from uuid import UUID

from crud.base import CRUDBase
from models.user import User
from schemas.user import UserCreate, UserUpdate
from core.security import get_password_hash, verify_password

class CRUDUser(CRUDBase[User, UserCreate, UserUpdate]):
    async def get_by_phone(self, db: AsyncSession, phone: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.phone == phone))
        return result.scalar_one_or_none()

    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        result = await db.execute(select(User).filter(User.email == email))
        return result.scalar_one_or_none()

    async def create(self, db: AsyncSession, *, obj_in: UserCreate) -> User:
        db_obj = User(
            phone=obj_in.phone,
            email=obj_in.email,
            first_name=obj_in.first_name,
            last_name=obj_in.last_name,
            hashed_password=get_password_hash(obj_in.password),
            mfa_secret=None
        )
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def authenticate(self, db: AsyncSession, phone: str, password: str) -> Optional[User]:
        user = await self.get_by_phone(db, phone)
        if not user:
            return None
        if not verify_password(password, user.hashed_password):
            return None
        return user

    async def update_mfa_secret(self, db: AsyncSession, user_id: UUID, secret: str) -> User:
        user = await self.get(db, user_id)
        user.mfa_secret = secret
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

user = CRUDUser(User)