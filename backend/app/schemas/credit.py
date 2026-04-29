from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.credit import CreditChangeType


class CreditChange(BaseModel):
    change_type: CreditChangeType
    amount: int
    description: Optional[str] = None


class CreditBalanceResponse(BaseModel):
    credit_balance: int
    free_conversions_left: int


class CreditLogResponse(BaseModel):
    id: int
    change_type: CreditChangeType
    amount: int
    balance_after: int
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class AdRewardRequest(BaseModel):
    pass  # 观看广告无需额外参数