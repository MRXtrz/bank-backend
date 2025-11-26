from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from core.database import get_db
from api.dependencies import get_current_active_user
from crud.account import account as account_crud
from schemas.account import AccountResponse, AccountCreate
from models.user import User

router = APIRouter()

@router.get("/", response_model=List[AccountResponse])
async def get_user_accounts(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    accounts = await account_crud.get_by_user_id(db, current_user.id)
    return accounts

@router.post("/", response_model=AccountResponse)
async def create_account(
    account_data: AccountCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    account_data.user_id = current_user.id
    account = await account_crud.create(db, obj_in=account_data)
    return account

@router.get("/{account_id}", response_model=AccountResponse)
async def get_account(
    account_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    account = await account_crud.get(db, account_id)
    if not account or account.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Account not found")
    return account