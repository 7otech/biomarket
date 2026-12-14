"""安全：pbkdf2 密码散列（stdlib 免依赖）+ JWT（开发者 / 管理员双主体）。"""

from __future__ import annotations

import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db

_bearer = HTTPBearer(auto_error=False)


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)
    return f"pbkdf2${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt_hex, dk_hex = stored.split("$", 2)
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), 100_000)
        return hmac.compare_digest(dk.hex(), dk_hex)
    except Exception:
        return False


def create_token(subject: str, role: str) -> str:
    """role: developer | admin。"""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(hours=settings.jwt_expire_hours)).timestamp()),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(token: str) -> dict:
    return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])


async def get_current_developer(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
):
    """当前登录开发者（401 未登录 / 403 非开发者或已停用）。"""
    if cred is None:
        raise HTTPException(401, "未登录")
    try:
        payload = decode_token(cred.credentials)
    except Exception:
        raise HTTPException(401, "登录已过期，请重新登录")
    if payload.get("role") != "developer":
        raise HTTPException(403, "仅开发者账号可访问")
    from app.models import Developer

    dev = (
        await db.execute(select(Developer).where(Developer.id == payload.get("sub")))
    ).scalar_one_or_none()
    if dev is None:
        raise HTTPException(401, "账号不存在")
    if dev.status != 1:
        raise HTTPException(403, "账号已停用")
    return dev


async def get_current_admin(
    cred: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: AsyncSession = Depends(get_db),
):
    """当前登录管理员。"""
    if cred is None:
        raise HTTPException(401, "未登录")
    try:
        payload = decode_token(cred.credentials)
    except Exception:
        raise HTTPException(401, "登录已过期，请重新登录")
    if payload.get("role") != "admin":
        raise HTTPException(403, "仅管理员可访问")
    from app.models import Admin

    admin = (
        await db.execute(select(Admin).where(Admin.id == payload.get("sub")))
    ).scalar_one_or_none()
    if admin is None:
        raise HTTPException(401, "管理员不存在")
    return admin
