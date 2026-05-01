from sqlalchemy.orm import Session
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from typing import Optional


class UserService:
    @staticmethod
    def get_user_by_openid(db: Session, openid: str) -> Optional[User]:
        return db.query(User).filter(User.openid == openid).first()

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        user = User(
            openid=user_data.openid,
            nickname=user_data.nickname,
            avatar_url=user_data.avatar_url
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_or_create_user(db: Session, openid: str, nickname: str = None, avatar_url: str = None) -> User:
        user = UserService.get_user_by_openid(db, openid)
        if not user:
            user_data = UserCreate(openid=openid, nickname=nickname, avatar_url=avatar_url)
            user = UserService.create_user(db, user_data)
        return user