from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.credit_service import CreditService
from app.models.credit import CreditChangeType
from app.schemas.credit import (
    CreditBalanceResponse,
    CreditRechargeRequest,
    CreditRechargeResponse,
    CreditAdRewardResponse,
    CreditHistoryResponse
)

router = APIRouter(prefix="/api/credits", tags=["积分"])


@router.get("/balance", response_model=CreditBalanceResponse)
def get_credit_balance(user_id: int, db: Session = Depends(get_db)):
    balance = CreditService.get_balance(db, user_id)
    return {"user_id": user_id, "balance": balance}


@router.post("/recharge", response_model=CreditRechargeResponse)
def recharge_credits(
    request: CreditRechargeRequest,
    db: Session = Depends(get_db)
):
    credits = request.amount * 10
    
    success = CreditService.add_credit(
        db,
        user_id=request.user_id,
        amount=credits,
        change_type=CreditChangeType.RECHARGE,
        description=f"充值 {request.amount} 元"
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    new_balance = CreditService.get_balance(db, request.user_id)
    return {
        "success": True,
        "credits_added": credits,
        "new_balance": new_balance
    }


@router.post("/ad-reward", response_model=CreditAdRewardResponse)
def ad_reward(user_id: int, db: Session = Depends(get_db)):
    reward_amount = 2
    
    success = CreditService.add_credit(
        db,
        user_id=user_id,
        amount=reward_amount,
        change_type=CreditChangeType.AD_REWARD,
        description="观看广告奖励"
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    new_balance = CreditService.get_balance(db, user_id)
    return {
        "success": True,
        "credits_earned": reward_amount,
        "new_balance": new_balance
    }


@router.get("/history", response_model=CreditHistoryResponse)
def get_credit_history(
    user_id: int,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    logs = CreditService.get_credit_history(db, user_id, limit, offset)
    return {"logs": logs}
