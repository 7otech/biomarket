"""数据库：async SQLAlchemy + asyncpg。"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    pass


engine = create_async_engine(settings.database_url, pool_size=5, max_overflow=10)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    """建表（create_all 幂等）+ 存量表轻量补列（IF NOT EXISTS）。"""
    from app import models  # noqa: F401 注册模型

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # admins 2026-12-15 扩展列（create_all 不 ALTER 存量表）
        from sqlalchemy import text

        for col, ddl in {
            "nickname": "VARCHAR(64) NOT NULL DEFAULT ''",
            "email": "VARCHAR(255) NOT NULL DEFAULT ''",
            "role": "VARCHAR(64) NOT NULL DEFAULT 'super'",
            "status": "INTEGER NOT NULL DEFAULT 1",
            "last_login_at": "TIMESTAMP WITH TIME ZONE",
        }.items():
            await conn.execute(
                text(f"ALTER TABLE admins ADD COLUMN IF NOT EXISTS {col} {ddl}")
            )
        await conn.execute(text("CREATE INDEX IF NOT EXISTS ix_admins_role ON admins (role)"))
        await conn.execute(text("CREATE INDEX IF NOT EXISTS ix_admins_status ON admins (status)"))
