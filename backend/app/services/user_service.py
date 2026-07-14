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

        # 新用户注册成功后，给邀请人发放邀请奖励（被邀请人本身不发）。
        # create_user 仅在新用户首次注册时调用，后续登录走 get_or_create_user 的现有分支，
        # 因此天然幂等，不会重复发放。description 含 "邀请用户{id}"，与 claim_invite_reward
        # 的幂等检查模式一致，避免旧触发点重复发放。
        if invited_by:
            from app.services.credit_service import CreditService
            from app.models.credit import CreditChangeType
            CreditService.add_credit(
                db,
                invited_by,
                CreditService.INVITE_REWARD_AMOUNT,
                CreditChangeType.INVITE_REWARD,
                description=f"邀请用户{user.id}注册奖励"
            )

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