from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from decimal import Decimal

from core.database import get_db
from api.dependencies import get_current_active_user
from services.payment import PaymentService
from schemas.transaction import InternalTransfer, ExternalTransfer, UtilityPayment, TransactionResponse
from models.user import User

router = APIRouter()

@router.post("/internal", response_model=TransactionResponse)
async def internal_transfer(
    transfer_data: InternalTransfer,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    payment_service = PaymentService(db)
    
    try:
        transaction = await payment_service.internal_transfer(
            from_account_id=transfer_data.from_account_id,
            to_account_number=transfer_data.to_account_number,
            amount=transfer_data.amount,
            description=transfer_data.description
        )
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Transfer failed")

@router.post("/external", response_model=TransactionResponse)
async def external_transfer(
    transfer_data: ExternalTransfer,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    pass

@router.post("/utility", response_model=TransactionResponse)
async def utility_payment(
    payment_data: UtilityPayment,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    payment_service = PaymentService(db)
    
    try:
        transaction = await payment_service.utility_payment(
            from_account_id=payment_data.from_account_id,
            service_provider=payment_data.service_provider,
            customer_account=payment_data.customer_account,
            amount=payment_data.amount,
            period=payment_data.period,
            description=payment_data.description
        )
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Payment failed")