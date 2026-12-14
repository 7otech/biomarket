"""管理后台：管理员登录 + 通用表 CRUD（开发者/专家/技能/连接器）。"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.catalog import KIND_MODELS, kind_model
from app.core.database import get_db
from app.core.security import (
    create_token,
    get_current_admin,
    verify_password,
)
from app.models import Admin, Developer

router = APIRouter(prefix="/admin", tags=["admin"])

TABLES: dict[str, Any] = {"developers": Developer, **KIND_MODELS}


class AdminLogin(BaseModel):
    username: str
    password: str


@router.post("/login")
async def admin_login(body: AdminLogin, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    admin = (
        await db.execute(select(Admin).where(Admin.username == body.username.strip()))
    ).scalar_one_or_none()
    if admin is None or not verify_password(body.password, admin.password_hash):
        raise HTTPException(401, "用户名或密码错误")
    return {"token": create_token(admin.id, "admin"), "username": admin.username}


@router.get("/tables")
async def list_tables(_: Admin = Depends(get_current_admin)) -> dict[str, Any]:
    return {
        "tables": [
            {"key": "developers", "label": "开发者"},
            {"key": "experts", "label": "专家"},
            {"key": "skills", "label": "技能"},
            {"key": "connectors", "label": "连接器"},
        ]
    }


@router.get("/{table}")
async def list_rows(
    table: str,
    q: str = Query(""),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    _: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    stmt = select(model)
    if q:
        like = f"%{q}%"
        if table == "developers":
            stmt = stmt.where(model.username.like(like) | model.nickname.like(like))
        else:
            stmt = stmt.where(model.name.like(like) | model.developer_name.like(like))
    rows = (
        (await db.execute(stmt.order_by(model.created_at.desc()).offset((page - 1) * size).limit(size)))
        .scalars()
        .all()
    )
    total = len((await db.execute(stmt)).scalars().all())
    return {"items": [r.to_dict() for r in rows], "total": total, "page": page, "size": size}


class StatusUpdate(BaseModel):
    status: int  # 1 正常 10 停用


@router.patch("/{table}/{row_id}/status")
async def set_status(
    table: str,
    row_id: str,
    body: StatusUpdate,
    _: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    if body.status not in (1, 10):
        raise HTTPException(400, "状态只能是 1（正常）或 10（停用）")
    row = (await db.execute(select(model).where(model.id == row_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "记录不存在")
    row.status = body.status
    await db.commit()
    return row.to_dict()


class RowUpdate(BaseModel):
    data: dict[str, Any]


@router.put("/{table}/{row_id}")
async def update_row(
    table: str,
    row_id: str,
    body: RowUpdate,
    _: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    row = (await db.execute(select(model).where(model.id == row_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "记录不存在")
    # 允许编辑的字段白名单（防主键/密码散列被改写）
    allowed = {
        "name", "description", "tags", "domain", "version", "sample_prompts",
        "price", "status", "expert_type", "config", "slug",
        "nickname", "real_name", "bio", "email", "website", "phone",
    }
    for k, v in (body.data or {}).items():
        if k in allowed and hasattr(row, k):
            setattr(row, k, v)
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.delete("/{table}/{row_id}", status_code=204)
async def delete_row(
    table: str,
    row_id: str,
    _: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    row = (await db.execute(select(model).where(model.id == row_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "记录不存在")
    if getattr(row, "package_object", ""):
        from app.services import storage

        storage.remove_package(row.package_object)
    await db.delete(row)
    await db.commit()
    return None
