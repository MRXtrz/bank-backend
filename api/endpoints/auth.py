from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import create_access_token, verify_mfa_token, generate_mfa_secret, generate_qr_code_uri
from crud.user import user as user_crud
from schemas.user import UserCreate, UserResponse, Token, MFAVerify
from api.dependencies import get_current_user

router = APIRouter()

@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    db_user = await user_crud.get_by_phone(db, phone=user_data.phone)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    
    user = await user_crud.create(db, obj_in=user_data)
    return user

@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    user = await user_crud.authenticate(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect phone or password"
        )
    
    if user.mfa_secret:
        return Token(
            access_token="",
            token_type="bearer",
            requires_mfa=True
        )
    
    access_token = create_access_token(data={"sub": user.phone})
    return Token(access_token=access_token, token_type="bearer")

@router.post("/verify-mfa", response_model=Token)
async def verify_mfa(mfa_data: MFAVerify, db: AsyncSession = Depends(get_db)):
    user = await user_crud.get_by_phone(db, mfa_data.phone)
    if not user or not user.mfa_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="MFA not setup for user"
        )
    
    if not verify_mfa_token(user.mfa_secret, mfa_data.token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid MFA token"
        )
    
    access_token = create_access_token(data={"sub": user.phone})
    return Token(access_token=access_token, token_type="bearer")

@router.post("/setup-mfa")
async def setup_mfa(
    current_user = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    secret = generate_mfa_secret()
    await user_crud.update_mfa_secret(db, current_user.id, secret)
    
    qr_code_uri = generate_qr_code_uri(current_user.phone, secret)
    return {"secret": secret, "qr_code_uri": qr_code_uri}