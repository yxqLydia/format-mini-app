from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.user_service import UserService
from app.schemas.user import UserResponse

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/login", response_model=UserResponse)
def wechat_login(
    code: str,
    nickname: str = None,
    avatar_url: str = None,
    db: Session = Depends(get_db)
):
    """
    微信登录接口
    code: 小程序wx.login返回的code
    """
    # TODO: 实际项目中需要通过微信API换取openid
    # 这里简化处理，直接用code作为openid标识
    openid = f"mock_openid_{code}"

    user = UserService.get_or_create_user(
        db,
        openid=openid,
        nickname=nickname,
        avatar_url=avatar_url
    )
    return user


@router.get("/profile", response_model=UserResponse)
def get_profile(
    user_id: int,
    db: Session = Depends(get_db)
):
    """获取用户信息"""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user