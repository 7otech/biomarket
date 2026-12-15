"""开发者认证与资料：注册 / 登录 / 忘记密码（邮件验证码）/ 我的资料。"""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request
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
from app.models import Developer, EmailCode, LoginLog
from app.services import mailer

router = APIRouter(prefix="/developers", tags=["developers"])


def _ip(req: Request) -> str:
    return req.headers.get("x-forwarded-for", "").split(",")[0].strip() or (req.client.host if req.client else "")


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
async def register(body: RegisterRequest, request: Request, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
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
    db.add(LoginLog(subject_type="developer", username=username, success=1, reason="注册", ip=_ip(request)))
    await db.commit()
    await db.refresh(dev)
    # 欢迎邮件（best-effort）
    if dev.email:
        mailer.send_mail(
            dev.email, "欢迎加入 BioAgent 应用市场",
            f"您好 {dev.nickname or dev.username}：\n\n欢迎注册 BioAgent 应用市场开发者账号！\n"
            "您可以在开发者中心发布专家、技能与连接器，上传安装包后即可被全平台用户安装。")
    return {"token": create_token(dev.id, "developer"), "developer": dev.to_dict()}


@router.post("/login")
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    ip = _ip(request)
    dev = (
        await db.execute(select(Developer).where(Developer.username == body.username.strip()))
    ).scalar_one_or_none()
    if dev is None or not verify_password(body.password, dev.password_hash):
        db.add(LoginLog(subject_type="developer", username=body.username.strip(), success=0,
                        reason="登录名或密码错误", ip=ip))
        await db.commit()
        raise HTTPException(401, "登录名或密码错误")
    if dev.status != 1:
        db.add(LoginLog(subject_type="developer", username=dev.username, success=0,
                        reason="账号已停用", ip=ip))
        await db.commit()
        raise HTTPException(403, "账号已停用，请联系管理员")
    dev.last_login_at = datetime.now(timezone.utc)
    db.add(LoginLog(subject_type="developer", username=dev.username, success=1, ip=ip))
    await db.commit()
    return {"token": create_token(dev.id, "developer"), "developer": dev.to_dict()}


class ForgotRequest(BaseModel):
    email: str


@router.post("/forgot-password")
async def forgot_password(body: ForgotRequest, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    """发送重置验证码到注册邮箱（不泄露账号是否存在）。"""
    email = body.email.strip().lower()
    dev = (
        await db.execute(select(Developer).where(Developer.email == email))
    ).scalar_one_or_none()
    if dev is not None and dev.status == 1:
        code = f"{random.randint(0, 999999):06d}"
        db.add(EmailCode(
            email=email, code=code, purpose="reset_pwd",
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
        ))
        await db.commit()
        mailer.send_mail(
            email, "【BioAgent 应用市场】密码重置验证码",
            f"您正在重置开发者账号（{dev.username}）的密码。\n\n验证码：{code}\n10 分钟内有效，请勿泄露。")
    return {"ok": True, "message": "若邮箱已注册，验证码已发送（10 分钟有效）"}


class ResetRequest(BaseModel):
    email: str
    code: str
    new_password: str


@router.post("/reset-password")
async def reset_password(body: ResetRequest, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    if len(body.new_password) < 6:
        raise HTTPException(400, "新密码至少 6 位")
    email = body.email.strip().lower()
    row = (
        await db.execute(
            select(EmailCode)
            .where(EmailCode.email == email, EmailCode.purpose == "reset_pwd",
                   EmailCode.code == body.code.strip(), EmailCode.used == 0)
            .order_by(EmailCode.id.desc())
            .limit(1)
        )
    ).scalar_one_or_none()
    if row is None or row.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
        raise HTTPException(400, "验证码无效或已过期")
    dev = (
        await db.execute(select(Developer).where(Developer.email == email))
    ).scalar_one_or_none()
    if dev is None:
        raise HTTPException(404, "账号不存在")
    row.used = 1
    dev.password_hash = hash_password(body.new_password)
    await db.commit()
    return {"ok": True}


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
