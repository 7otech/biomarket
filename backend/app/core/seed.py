"""启动种子：超级管理员 + 内置 RBAC 角色 + MinIO bucket（全部幂等）。"""

from __future__ import annotations

import logging

from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.core.security import BUILTIN_ROLES, hash_password, invalidate_role_cache
from app.models import Admin, Role
from app.services import storage

logger = logging.getLogger(__name__)


async def seed_admin() -> None:
    """首个超级管理员（env 可配；已存在不覆盖）。"""
    async with AsyncSessionLocal() as db:
        exists = (
            await db.execute(select(Admin).where(Admin.username == settings.admin_username))
        ).scalar_one_or_none()
        if exists is None:
            db.add(Admin(username=settings.admin_username, password_hash=hash_password(settings.admin_password)))
            await db.commit()
            logger.info("admin seeded: %s", settings.admin_username)


async def seed_roles() -> None:
    """内置 RBAC 角色（幂等，只增不改——运营可能已调整内置角色权限）。"""
    async with AsyncSessionLocal() as db:
        for rd in BUILTIN_ROLES:
            row = (
                await db.execute(select(Role).where(Role.code == rd["code"]))
            ).scalar_one_or_none()
            if row is None:
                db.add(Role(code=rd["code"], name=rd["name"], description=rd["description"],
                            permissions=rd["permissions"], is_builtin=1))
        await db.commit()
    invalidate_role_cache()


async def seed_all() -> None:
    await seed_admin()
    await seed_roles()
    storage.ensure_bucket()
