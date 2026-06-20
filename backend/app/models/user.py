from sqlalchemy import Column, Integer, String, DateTime, func
from app.core.database import Base
import random
import string


def _generate_invite_code() -> str:
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    openid = Column(String(128), unique=True, index=True, nullable=False)
    nickname = Column(String(64), nullable=True)
    avatar_url = Column(String(256), nullable=True)
    credit_balance = Column(Integer, default=0)
    free_conversions_left = Column(Integer, default=5)  # 新用户5次免费
    membership_level = Column(String(16), default="free")  # free, silver, gold
    invite_code = Column(String(6), unique=True, index=True, nullable=False, default=_generate_invite_code)
    invited_by = Column(Integer, nullable=True)  # 邀请人 user_id
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())