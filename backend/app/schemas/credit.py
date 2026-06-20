from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.credit import CreditChangeType


class CreditBalanceResponse(BaseModel):
    user_id: int
    balance: int
    free_conversions_left: int = 0


class CreditRechargeRequest(BaseModel):
    user_id: int
    amount: int = Field(..., gt=0, description="充值金额（元）")


class CreditRechargeResponse(BaseModel):
    success: bool
    credits_added: int
    new_balance: int


class CreditAdRewardResponse(BaseModel):
    success: bool
    credits_earned: int
    new_balance: int


class ShareRewardRequest(BaseModel):
    user_id: int


class ShareRewardResponse(BaseModel):
    success: bool
    message: str
    new_balance: int


class InviteRewardRequest(BaseModel):
    inviter_id: int
    new_user_id: int


class InviteRewardResponse(BaseModel):
    success: bool
    message: str


class CheckinStatusResponse(BaseModel):
    checked_in_today: bool
    consecutive_days: int
    bonus_threshold: int
    can_get_bonus: bool


class CheckinResponse(BaseModel):
    success: bool
    message: str
    new_balance: int
    consecutive_days: int


class CreditLogResponse(BaseModel):
    id: int
    change_type: CreditChangeType
    amount: int
    balance_after: int
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class CreditHistoryResponse(BaseModel):
    logs: List[CreditLogResponse]
