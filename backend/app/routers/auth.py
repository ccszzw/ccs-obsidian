from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.core.security import create_access_token, get_current_user
from app.database import get_db
from app.models.user import User
from app.schemas.auth import Token, UserOut, WxLoginRequest
from app.services.wx import wx_code_to_session

router = APIRouter(prefix="/api/auth", tags=["auth"])


class DevLoginRequest(BaseModel):
    openid: str = Field(min_length=1, max_length=64)
    role: str = Field(default="user", pattern="^(user|admin)$")


@router.post("/wxlogin", response_model=Token)
async def wxlogin(body: WxLoginRequest, db: Session = Depends(get_db)):
    data = await wx_code_to_session(body.code)
    openid = data["openid"]
    user = db.execute(select(User).where(User.openid == openid)).scalar_one_or_none()
    if user is None:
        user = User(openid=openid)
        db.add(user)
        db.commit()
        db.refresh(user)
    if openid in settings.admin_openid_set and user.role != "admin":
        user.role = "admin"
        db.commit()
    return Token(access_token=create_access_token(user.id))


@router.post("/dev-login", response_model=Token)
def dev_login(body: DevLoginRequest, db: Session = Depends(get_db)):
    """开发模式专用登录:指定 openid/role 直接发 token,便于演示管理端。"""
    if not settings.DEBUG:
        raise HTTPException(status_code=403, detail="仅开发模式可用")
    user = db.execute(select(User).where(User.openid == body.openid)).scalar_one_or_none()
    if user is None:
        user = User(openid=body.openid, role=body.role)
        db.add(user)
        db.commit()
        db.refresh(user)
    else:
        if body.role == "admin":
            user.role = "admin"
            db.commit()
    return Token(access_token=create_access_token(user.id))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
