from sqlalchemy import Column, Integer, String, DateTime, Enum, func
import enum
from app.core.database import Base


class CreditChangeType(str, enum.Enum):
    RECHARGE = "recharge"
    CONSUME = "consume"
    AD_REWARD = "ad_reward"
    FREE = "free"
    SHARE_REWARD = "share_reward"
    INVITE_REWARD = "invite_reward"
    DAILY_CHECKIN = "daily_checkin"
    CHECKIN_BONUS = "checkin_bonus"
    REFUND = "refund"


class CreditLog(Base):
    __tablename__ = "credit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    change_type = Column(Enum(CreditChangeType), nullable=False)
    amount = Column(Integer, nullable=False)  # 正数增加，负数减少
    balance_after = Column(Integer, nullable=False)
    description = Column(String(256), nullable=True)
    created_at = Column(DateTime, server_default=func.now())