from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from uuid import UUID

from core.database import get_db
from api.dependencies import get_current_active_user
from crud.card import card as card_crud
from crud.account import account as account_crud
from schemas.card import CardResponse, CardCreate, CardLimits
from models.user import User

router = APIRouter()

@router.get("/", response_model=List[CardResponse])
async def get_user_cards(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    cards = await card_crud.get_by_user_id(db, current_user.id)
    return cards

@router.post("/", response_model=CardResponse, status_code=201)
async def create_card(
    card_data: CardCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    account = await account_crud.get(db, card_data.account_id)
    if not account or account.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Account not found")
    
    card = await card_crud.create(db, obj_in=card_data)
    return card

@router.post("/{card_id}/block")
async def block_card(
    card_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    card = await card_crud.get_with_account(db, card_id)
    if not card or not card.account or card.account.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Card not found")
    
    card = await card_crud.update(db, db_obj=card, obj_in={"is_blocked": True})
    return {"message": "Card blocked successfully"}

@router.post("/{card_id}/unblock")
async def unblock_card(
    card_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    card = await card_crud.get_with_account(db, card_id)
    if not card or not card.account or card.account.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Card not found")
    
    card = await card_crud.update(db, db_obj=card, obj_in={"is_blocked": False})
    return {"message": "Card unblocked successfully"}

@router.put("/{card_id}/limits")
async def update_card_limits(
    card_id: UUID,
    limits: CardLimits,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    card = await card_crud.get_with_account(db, card_id)
    if not card or not card.account or card.account.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Card not found")
    
    update_payload = limits.model_dump(exclude_unset=True, exclude_none=True)
    if not update_payload:
        raise HTTPException(status_code=400, detail="No limits provided")
    
    card = await card_crud.update(db, db_obj=card, obj_in=update_payload)
    return {"message": "Card limits updated successfully"}