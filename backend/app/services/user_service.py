from sqlalchemy.orm import Session
from app.models.user import User, _generate_invite_code
from app.schemas.user import UserCreate, UserResponse
from typing import Optional
import random
import string


def _generate_default_nickname() -> str:
    suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))
    return f"微信用户{suffix}"


class UserService:
    @staticmethod
    def get_user_by_openid(db: Session, openid: str) -> Optional[User]:
        return db.query(User).filter(User.openid == openid).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_invite_code(db: Session, invite_code: str) -> Optional[User]:
        return db.query(User).filter(User.invite_code == invite_code).first()

    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        nickname = user_data.nickname or _generate_default_nickname()

        # 生成唯一邀请码
        invite_code = _generate_invite_code()
        while db.query(User).filter(User.invite_code == invite_code).first():
            invite_code = _generate_invite_code()

        # 解析邀请人
        invited_by = None
        if user_data.invited_by_code:
            inviter = UserService.get_user_by_invite_code(db, user_data.invited_by_code)
            if inviter:
                invited_by = inviter.id

        user = User(
            openid=user_data.openid,
            nickname=nickname,
            avatar_url=user_data.avatar_url,
            invite_code=invite_code,
            invited_by=invited_by
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_or_create_user(db: Session, openid: str, nickname: str = None, avatar_url: str = None, invited_by_code: str = None) -> User:
        user = UserService.get_user_by_openid(db, openid)
        if not user:
            user_data = UserCreate(openid=openid, nickname=nickname, avatar_url=avatar_url, invited_by_code=invited_by_code)
            user = UserService.create_user(db, user_data)
        return user

    @staticmethod
    def update_profile(db: Session, user_id: int, nickname: str = None, avatar_url: str = None) -> Optional[User]:
        user = UserService.get_user_by_id(db, user_id)
        if not user:
            return None
        if nickname is not None:
            user.nickname = nickname
        if avatar_url is not None:
            user.avatar_url = avatar_url
        db.commit()
        db.refresh(user)
        return user