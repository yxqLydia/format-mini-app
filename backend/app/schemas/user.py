from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    openid: str


class UserResponse(UserBase):
    id: int
    openid: str
    credit_balance: int
    free_conversions_left: int
    membership_level: str
    created_at: datetime

    class Config:
        from_attributes = True


class UserProfile(UserResponse):
    pass