"""开发者认证与资料：注册 / 登录 / 我的资料。"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    create_token,
    get_current_developer,
    hash_password,
    verify_password,
)
from app.models import Developer

router = APIRouter(prefix="/developers", tags=["developers"])


class RegisterRequest(BaseModel):
    username: str
    password: str
    nickname: str = ""
    email: str = ""


class LoginRequest(BaseModel):
    username: str
    password: str


class ProfileUpdate(BaseModel):
    nickname: str | None = None
    real_name: str | None = None
    bio: str | None = None
    email: str | None = None
    website: str | None = None
    phone: str | None = None
    password: str | None = None  # 修改密码


@router.post("/register", status_code=201)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    username = body.username.strip()
    if not username or len(username) < 3:
        raise HTTPException(400, "登录名至少 3 个字符")
    if len(body.password) < 6:
        raise HTTPException(400, "密码至少 6 位")
    exists = (
        await db.execute(select(Developer.id).where(Developer.username == username))
    ).scalar_one_or_none()
    if exists:
        raise HTTPException(409, "登录名已被注册")
    dev = Developer(
        username=username,
        nickname=body.nickname.strip() or username,
        email=body.email.strip(),
        password_hash=hash_password(body.password),
    )
    db.add(dev)
    await db.commit()
    await db.refresh(dev)
    return {"token": create_token(dev.id, "developer"), "developer": dev.to_dict()}


@router.post("/login")
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    dev = (
        await db.execute(select(Developer).where(Developer.username == body.username.strip()))
    ).scalar_one_or_none()
    if dev is None or not verify_password(body.password, dev.password_hash):
        raise HTTPException(401, "登录名或密码错误")
    if dev.status != 1:
        raise HTTPException(403, "账号已停用，请联系管理员")
    dev.last_login_at = datetime.now(timezone.utc)
    await db.commit()
    return {"token": create_token(dev.id, "developer"), "developer": dev.to_dict()}


@router.get("/me")
async def get_me(dev: Developer = Depends(get_current_developer)) -> dict[str, Any]:
    return dev.to_dict()


@router.put("/me")
async def update_me(
    body: ProfileUpdate,
    db: AsyncSession = Depends(get_db),
    dev: Developer = Depends(get_current_developer),
) -> dict[str, Any]:
    data = body.model_dump(exclude_unset=True)
    if data.get("password"):
        dev.password_hash = hash_password(data.pop("password"))
    for k, v in data.items():
        setattr(dev, k, v)
    await db.commit()
    await db.refresh(dev)
    return dev.to_dict()
