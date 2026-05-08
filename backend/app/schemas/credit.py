from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models.credit import CreditChangeType


class CreditBalanceResponse(BaseModel):
    user_id: int
    balance: int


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