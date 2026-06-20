from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    openid: str
    invited_by_code: Optional[str] = None


class UserResponse(UserBase):
    id: int
    openid: str
    credit_balance: int
    free_conversions_left: int
    membership_level: str
    invite_code: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfile(UserResponse):
    pass