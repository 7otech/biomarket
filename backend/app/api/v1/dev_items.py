"""开发者条目管理：我的作品 CRUD + 安装包上传。"""

from __future__ import annotations

import io
import re
import zipfile
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.catalog import KIND_MODELS, kind_model
from app.core.config import settings
from app.core.database import get_db
from app.core.security import get_current_developer
from app.models import Developer
from app.services import storage

router = APIRouter(prefix="/dev", tags=["developer-items"])

_MAX_ZIP = 50 * 1024 * 1024


def _slugify(name: str, fallback: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]+", "-", (name or "").strip()).strip("-").lower()
    return s or fallback


class ItemUpsert(BaseModel):
    name: str
    description: str = ""
    tags: list[str] = []
    domain: str = ""
    version: str = "1.0.0"
    sample_prompts: list[str] = []
    price: float = 0.0
    expert_type: int | None = None  # 仅专家：1=专家 2=专家团
    config: dict[str, Any] | None = None  # 仅连接器
    slug: str | None = None


@router.get("/items")
async def my_items(
    dev: Developer = Depends(get_current_developer),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """我的全部作品（三类分组返回）。"""
    out: dict[str, list] = {}
    for kind, model in KIND_MODELS.items():
        rows = (
            (await db.execute(
                select(model).where(model.developer_id == dev.id).order_by(model.created_at.desc())
            ))
            .scalars()
            .all()
        )
        out[kind] = [r.to_dict() for r in rows]
    return out


@router.post("/{kind}", status_code=201)
async def create_item(
    kind: str,
    body: ItemUpsert,
    dev: Developer = Depends(get_current_developer),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = kind_model(kind)
    if not body.name.strip():
        raise HTTPException(400, "名称必填")
    import secrets

    fallback_slug = f"{kind[:3]}-{secrets.token_hex(4)}"
    slug = _slugify(body.slug or body.name, fallback_slug)
    if len(slug) < 3:
        slug = fallback_slug  # 纯中文名 slugify 后过短（如"A股"→"a"），用随机兜底
    # slug 唯一兜底
    n = 2
    base = slug
    while (
        await db.execute(select(model.id).where(model.slug == slug))
    ).scalar_one_or_none():
        slug = f"{base}-{n}"
        n += 1
    kwargs: dict[str, Any] = dict(
        name=body.name.strip(),
        description=body.description,
        tags=body.tags,
        domain=body.domain,
        version=body.version or "1.0.0",
        sample_prompts=body.sample_prompts,
        price=body.price or 0.0,
        developer_id=dev.id,
        developer_name=dev.nickname or dev.username,
        slug=slug,
        install_url=f"{settings.public_url}/api/v1/download?slug={slug}",
    )
    row = model(**kwargs)
    if kind == "experts" and body.expert_type in (1, 2):
        row.expert_type = body.expert_type
    if kind == "connectors" and body.config is not None:
        row.config = body.config
    db.add(row)
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.put("/{kind}/{item_id}")
async def update_item(
    kind: str,
    item_id: str,
    body: ItemUpsert,
    dev: Developer = Depends(get_current_developer),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = kind_model(kind)
    row = (
        await db.execute(select(model).where(model.id == item_id))
    ).scalar_one_or_none()
    if row is None or row.developer_id != dev.id:
        raise HTTPException(404, "条目不存在")
    row.name = body.name.strip() or row.name
    row.description = body.description
    row.tags = body.tags
    row.domain = body.domain
    row.version = body.version or row.version
    row.sample_prompts = body.sample_prompts
    row.price = body.price or 0.0
    if kind == "experts" and body.expert_type in (1, 2):
        row.expert_type = body.expert_type
    if kind == "connectors" and body.config is not None:
        row.config = body.config
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.delete("/{kind}/{item_id}", status_code=204)
async def delete_item(
    kind: str,
    item_id: str,
    dev: Developer = Depends(get_current_developer),
    db: AsyncSession = Depends(get_db),
):
    model = kind_model(kind)
    row = (
        await db.execute(select(model).where(model.id == item_id))
    ).scalar_one_or_none()
    if row is None or row.developer_id != dev.id:
        raise HTTPException(404, "条目不存在")
    if row.package_object:
        await storage.remove_package(row.package_object)
    await db.delete(row)
    await db.commit()
    return None


@router.post("/{kind}/{item_id}/package")
async def upload_package(
    kind: str,
    item_id: str,
    file: UploadFile,
    dev: Developer = Depends(get_current_developer),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    """上传安装包 zip（覆盖式更新，usage 计数不清零）。"""
    model = kind_model(kind)
    row = (
        await db.execute(select(model).where(model.id == item_id))
    ).scalar_one_or_none()
    if row is None or row.developer_id != dev.id:
        raise HTTPException(404, "条目不存在")
    blob = await file.read()
    if len(blob) > _MAX_ZIP:
        raise HTTPException(400, "安装包超过 50MB 上限")
    try:
        zipfile.ZipFile(io.BytesIO(blob))
    except zipfile.BadZipFile:
        raise HTTPException(400, "安装包必须是合法 zip")
    obj = f"packages/{kind}/{row.id}/v{row.version or '1.0.0'}-{row.slug}.zip"
    await storage.put_package(obj, blob)
    row.package_object = obj
    await db.commit()
    return {"ok": True, "install_url": row.install_url, "size": len(blob)}
