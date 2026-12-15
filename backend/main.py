"""BioAgent 应用市场后端（专家/技能/连接器）。"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal, init_db
from app.core.security import hash_password

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    # 管理员种子（env 可配；已存在不覆盖）
    from app.models import Admin

    async with AsyncSessionLocal() as db:
        exists = (
            await db.execute(select(Admin).where(Admin.username == settings.admin_username))
        ).scalar_one_or_none()
        if exists is None:
            db.add(Admin(username=settings.admin_username, password_hash=hash_password(settings.admin_password)))
            await db.commit()
            logger.info("admin seeded: %s", settings.admin_username)
        # 内置 RBAC 角色种子（幂等 upsert）
        from app.core.security import BUILTIN_ROLES, invalidate_role_cache
        from app.models import Role

        for rd in BUILTIN_ROLES:
            row = (
                await db.execute(select(Role).where(Role.code == rd["code"]))
            ).scalar_one_or_none()
            if row is None:
                db.add(Role(code=rd["code"], name=rd["name"], description=rd["description"],
                            permissions=rd["permissions"], is_builtin=1))
        await db.commit()
        invalidate_role_cache()
    # MinIO bucket 幂等创建
    from app.services import storage

    storage.ensure_bucket()
    yield


app = FastAPI(title="BioAgent 应用市场", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.api.v1 import admin, admin_ops, catalog, dev_items, developers  # noqa: E402

app.include_router(catalog.router, prefix="/api/v1")
app.include_router(developers.router, prefix="/api/v1")
app.include_router(dev_items.router, prefix="/api/v1")
# admin_ops（dashboard/admins/roles/logs/mail 等具名路由）必须先于 admin 的 /{table} 泛化路由
app.include_router(admin_ops.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health() -> dict:
    return {"ok": True, "service": "biomarket"}
