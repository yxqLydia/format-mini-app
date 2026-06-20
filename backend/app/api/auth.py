from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.config import settings
from app.services.user_service import UserService
from app.schemas.user import UserResponse
import os
import uuid
import httpx

router = APIRouter(prefix="/api/auth", tags=["认证"])


class LoginRequest(BaseModel):
    code: str
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    invited_by_code: Optional[str] = None


class UpdateProfileRequest(BaseModel):
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None


async def _resolve_openid(code: str) -> str:
    """根据 code 获取 openid。开发阶段使用 mock，生产环境调用微信 jscode2session。"""
    if settings.WECHAT_MOCK_MODE:
        # Mock 模式：用固定值保证同一设备每次登录都返回同一 openid
        # 开发时所有请求共用一个 mock openid，避免因 wx.login code 变化而创建重复用户
        return "mock_openid_dev_user"

    # 生产环境：调用微信 jscode2session 接口换取真实 openid
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.WECHAT_APP_ID,
        "secret": settings.WECHAT_APP_SECRET,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()

    if "errcode" in data and data["errcode"] != 0:
        raise HTTPException(
            status_code=400,
            detail=f"微信认证失败: {data.get('errmsg', '未知错误')}"
        )

    openid = data.get("openid")
    if not openid:
        raise HTTPException(status_code=400, detail="微信认证失败: 未获取到 openid")

    return openid


@router.post("/login", response_model=UserResponse)
async def wechat_login(request: LoginRequest, db: Session = Depends(get_db)):
    openid = await _resolve_openid(request.code)
    user = UserService.get_or_create_user(
        db,
        openid=openid,
        nickname=request.nickname,
        avatar_url=request.avatar_url,
        invited_by_code=request.invited_by_code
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


@router.put("/profile", response_model=UserResponse)
def update_profile(
    user_id: int,
    request: UpdateProfileRequest,
    db: Session = Depends(get_db)
):
    """更新用户昵称和头像"""
    user = UserService.update_profile(db, user_id, request.nickname, request.avatar_url)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    return user


@router.post("/upload-avatar")
def upload_avatar(
    user_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """上传用户头像，返回头像 URL"""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")

    avatar_dir = os.path.join(settings.UPLOAD_DIR, "avatars")
    os.makedirs(avatar_dir, exist_ok=True)

    ext = os.path.splitext(file.filename or "avatar.jpg")[1] or ".jpg"
    filename = f"{user_id}_{uuid.uuid4().hex[:8]}{ext}"
    file_path = os.path.join(avatar_dir, filename)

    with open(file_path, "wb") as f:
        content = file.file.read()
        f.write(content)

    avatar_url = f"/api/files/download-avatar/{filename}"
    user = UserService.update_profile(db, user_id, avatar_url=avatar_url)

    return {"avatar_url": avatar_url}