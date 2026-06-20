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
    ShareRewardRequest,
    ShareRewardResponse,
    InviteRewardRequest,
    InviteRewardResponse,
    CheckinStatusResponse,
    CheckinResponse,
    CreditHistoryResponse
)

router = APIRouter(prefix="/api/credits", tags=["积分"])


@router.get("/balance", response_model=CreditBalanceResponse)
def get_credit_balance(user_id: int, db: Session = Depends(get_db)):
    from app.models.user import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return {
        "user_id": user_id,
        "balance": user.credit_balance,
        "free_conversions_left": user.free_conversions_left
    }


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


@router.post("/share-reward", response_model=ShareRewardResponse)
def claim_share_reward(request: ShareRewardRequest, db: Session = Depends(get_db)):
    success, message, new_balance = CreditService.claim_share_reward(db, request.user_id)
    return {
        "success": success,
        "message": message,
        "new_balance": new_balance
    }


@router.post("/invite-reward", response_model=InviteRewardResponse)
def claim_invite_reward(request: InviteRewardRequest, db: Session = Depends(get_db)):
    success, message = CreditService.claim_invite_reward(db, request.inviter_id, request.new_user_id)
    return {
        "success": success,
        "message": message
    }


@router.get("/checkin-status", response_model=CheckinStatusResponse)
def get_checkin_status(user_id: int, db: Session = Depends(get_db)):
    status = CreditService.get_checkin_status(db, user_id)
    if "error" in status:
        raise HTTPException(status_code=404, detail=status["error"])
    return status


@router.post("/checkin", response_model=CheckinResponse)
def daily_checkin(user_id: int, db: Session = Depends(get_db)):
    success, message, new_balance, consecutive_days = CreditService.daily_checkin(db, user_id)
    return {
        "success": success,
        "message": message,
        "new_balance": new_balance,
        "consecutive_days": consecutive_days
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
