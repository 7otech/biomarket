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
    """当前登录管理员（401 未登录 / 403 已停用）。"""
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
    if admin.status != 1:
        raise HTTPException(403, "账号已停用")
    return admin


# ─── RBAC ──────────────────────────────────────────────────

# 权限目录（后台「角色权限」页展示与勾选；super 角色恒等于全部）
PERMISSIONS: list[dict] = [
    {"group": "内容管理", "items": [
        {"code": "content.expert.manage", "label": "专家（查/改/删/停用）"},
        {"code": "content.skill.manage", "label": "技能（查/改/删/停用）"},
        {"code": "content.connector.manage", "label": "连接器（查/改/删/停用）"},
    ]},
    {"group": "用户与权限", "items": [
        {"code": "user.developer.manage", "label": "开发者管理（查/改/停用/重置密码）"},
        {"code": "user.admin.manage", "label": "管理员管理（建/改/停用/重置密码）"},
        {"code": "user.rbac.manage", "label": "角色权限管理"},
    ]},
    {"group": "系统管理", "items": [
        {"code": "system.log.view", "label": "日志查看（操作/登录日志）"},
        {"code": "system.mail.manage", "label": "邮件配置（查看/测试发送）"},
        {"code": "system.dashboard.view", "label": "概览仪表盘"},
    ]},
]
ALL_PERMS: frozenset[str] = frozenset(
    it["code"] for g in PERMISSIONS for it in g["items"]
)

# 表 → 所需权限码（admin 通用表接口按表门禁）
TABLE_PERM: dict[str, str] = {
    "experts": "content.expert.manage",
    "skills": "content.skill.manage",
    "connectors": "content.connector.manage",
    "developers": "user.developer.manage",
}

# 内置角色种子（启动 upsert）
BUILTIN_ROLES: list[dict] = [
    {"code": "ops", "name": "运营", "description": "内容与开发者管理，无 RBAC/管理员/邮件权限",
     "permissions": ["content.expert.manage", "content.skill.manage", "content.connector.manage",
                      "user.developer.manage", "system.log.view", "system.dashboard.view"]},
    {"code": "viewer", "name": "只读", "description": "只读查看（概览 + 日志）",
     "permissions": ["system.dashboard.view", "system.log.view"]},
]

_role_cache: dict[str, frozenset[str]] = {}


async def admin_perms(db: AsyncSession, admin) -> frozenset[str]:
    """管理员有效权限码集合：super=全部；其余查角色表（带进程缓存）。"""
    if admin.role == "super":
        return ALL_PERMS
    cached = _role_cache.get(admin.role)
    if cached is not None:
        return cached
    from app.models import Role

    role = (
        await db.execute(select(Role).where(Role.code == admin.role))
    ).scalar_one_or_none()
    perms = frozenset((role.permissions or []) if role else [])
    _role_cache[admin.role] = perms
    return perms


def invalidate_role_cache(code: str | None = None) -> None:
    if code:
        _role_cache.pop(code, None)
    else:
        _role_cache.clear()


def require_perm_sync() -> None:  # pragma: no cover - 占位防误用，端点一律用 require_perm_async/perm_dependency
    raise NotImplementedError


async def require_perm_async(db: AsyncSession, admin, code: str) -> None:
    if code not in await admin_perms(db, admin):
        raise HTTPException(403, f"无权限：需要 {code}")


def perm_dependency(code: str):
    """FastAPI Depends 工厂：按权限码门禁端点。"""
    async def _dep(
        admin=Depends(get_current_admin),
        db: AsyncSession = Depends(get_db),
    ):
        await require_perm_async(db, admin, code)
        return admin
    return _dep
