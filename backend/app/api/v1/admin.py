"""管理后台：通用表 CRUD（开发者/专家/技能/连接器）。

按 TABLE_PERM 权限码门禁（见 app.core.security），写操作记 admin_logs。
登录/仪表盘/管理员/RBAC/日志/邮件端点见 admin_ops.py。
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import client_ip, write_admin_log
from app.api.v1.catalog import KIND_MODELS, kind_model
from app.core.database import get_db
from app.core.security import (
    TABLE_PERM,
    get_current_admin,
    require_perm_async,
)
from app.models import Admin, Developer

router = APIRouter(prefix="/admin", tags=["admin"])

TABLES: dict[str, Any] = {"developers": Developer, **KIND_MODELS}


async def _gate(db: AsyncSession, admin: Admin, table: str) -> None:
    code = TABLE_PERM.get(table)
    if code:
        await require_perm_async(db, admin, code)


@router.get("/tables")
async def list_tables(admin: Admin = Depends(get_current_admin)) -> dict[str, Any]:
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
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    await _gate(db, admin, table)
    stmt = select(model)
    if q:
        like = f"%{q}%"
        if table == "developers":
            stmt = stmt.where(model.username.like(like) | model.nickname.like(like))
        else:
            stmt = stmt.where(model.name.like(like) | model.developer_name.like(like))
    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
    rows = (
        (await db.execute(stmt.order_by(model.created_at.desc()).offset((page - 1) * size).limit(size)))
        .scalars()
        .all()
    )
    return {"items": [r.to_dict() for r in rows], "total": total, "page": page, "size": size}


class StatusUpdate(BaseModel):
    status: int  # 1 正常 10 停用


@router.patch("/{table}/{row_id}/status")
async def set_status(
    table: str,
    row_id: str,
    body: StatusUpdate,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    await _gate(db, admin, table)
    if body.status not in (1, 10):
        raise HTTPException(400, "状态只能是 1（正常）或 10（停用）")
    row = (await db.execute(select(model).where(model.id == row_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "记录不存在")
    row.status = body.status
    await write_admin_log(db, admin, "status", table.rstrip("s"), getattr(row, "name", getattr(row, "username", row_id)),
                          f"状态置为 {body.status}", client_ip(request))
    await db.commit()
    return row.to_dict()


class RowUpdate(BaseModel):
    data: dict[str, Any]


@router.put("/{table}/{row_id}")
async def update_row(
    table: str,
    row_id: str,
    body: RowUpdate,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    await _gate(db, admin, table)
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
    await write_admin_log(db, admin, "update", table.rstrip("s"), getattr(row, "name", getattr(row, "username", row_id)),
                          f"编辑字段：{sorted(k for k in (body.data or {}) if k in allowed)}", client_ip(request))
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.delete("/{table}/{row_id}", status_code=204)
async def delete_row(
    table: str,
    row_id: str,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    model = TABLES.get(table)
    if model is None:
        raise HTTPException(404, f"未知表：{table}")
    await _gate(db, admin, table)
    row = (await db.execute(select(model).where(model.id == row_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "记录不存在")
    if getattr(row, "package_object", ""):
        from app.services import storage

        await storage.remove_package(row.package_object)
    await write_admin_log(db, admin, "delete", table.rstrip("s"), getattr(row, "name", getattr(row, "username", row_id)), "", client_ip(request))
    await db.delete(row)
    await db.commit()
    return None
