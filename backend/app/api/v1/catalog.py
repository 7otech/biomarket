"""开放目录（门户）：浏览/检索/详情 + 安装包下载（hub 兼容）。

- GET  /catalog/{kind}            列表（q/domain/tag 过滤 + 分页，仅正常状态）
- GET  /catalog/{kind}/{slug}     详情
- GET  /download?slug=            包下载（bioagent install_skill hub 兼容；usage_count+1）
- GET  /skills/{slug}             包元数据（hub 兼容，bioagent 下载前探测）
- GET  /packages/{kind}/{id}/download  按 id 下载（install_url 直链）
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import String as SAString, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.models import Connector, Expert, Skill
from app.services import storage

router = APIRouter(tags=["catalog"])

KIND_MODELS: dict[str, Any] = {"experts": Expert, "skills": Skill, "connectors": Connector}


def kind_model(kind: str):
    m = KIND_MODELS.get(kind)
    if m is None:
        raise HTTPException(404, f"未知类型：{kind}（可选 experts/skills/connectors）")
    return m


def _with_install_url(d: dict) -> dict:
    """install_url 缺省 = 按 slug 的下载直链。"""
    if not d.get("install_url"):
        d["install_url"] = f"{settings.public_url}/api/v1/download?slug={d['slug']}"
    return d


@router.get("/catalog/{kind}")
async def list_items(
    kind: str,
    q: str = Query("", description="关键字（名称/描述/开发者）"),
    domain: str = Query("", description="领域过滤"),
    tag: str = Query("", description="标签过滤"),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    model = kind_model(kind)
    stmt = select(model).where(model.status == 1)
    if q:
        like = f"%{q}%"
        stmt = stmt.where(or_(model.name.like(like), model.description.like(like), model.developer_name.like(like)))
    if domain:
        stmt = stmt.where(model.domain == domain)
    if tag:
        stmt = stmt.where(model.tags.cast(SAString).like(f'%"{tag}"%'))
    total = len((await db.execute(stmt)).scalars().all())
    rows = (
        (await db.execute(stmt.order_by(model.usage_count.desc(), model.created_at.desc()).offset((page - 1) * size).limit(size)))
        .scalars()
        .all()
    )
    return {
        "items": [_with_install_url(r.to_dict()) for r in rows],
        "total": total,
        "page": page,
        "size": size,
    }


@router.get("/developers/{dev_id}")
async def get_developer_public(dev_id: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    """开发者公开主页：公开资料 + 其上架作品（仅正常状态）。"""
    from app.models import Developer

    dev = (
        await db.execute(select(Developer).where(Developer.id == dev_id))
    ).scalar_one_or_none()
    if dev is None or dev.status != 1:
        raise HTTPException(404, "开发者不存在")
    items: dict[str, list] = {}
    for kind, model in KIND_MODELS.items():
        rows = (
            (await db.execute(
                select(model).where(model.developer_id == dev.id, model.status == 1)
                .order_by(model.usage_count.desc())
            ))
            .scalars()
            .all()
        )
        items[kind] = [_with_install_url(r.to_dict()) for r in rows]
    return {"developer": dev.to_dict(public=True), "items": items}


@router.get("/catalog/{kind}/{slug}")
async def get_item(kind: str, slug: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    model = kind_model(kind)
    row = (
        await db.execute(
            select(model).where((model.slug == slug) | (model.id == slug))
        )
    ).scalar_one_or_none()
    if row is None or row.status != 1:
        raise HTTPException(404, "条目不存在或已停用")
    d = _with_install_url(row.to_dict())
    d["kind"] = kind
    return d


async def _download_by_slug(db: AsyncSession, slug: str) -> tuple[Any, Any]:
    """slug → (model, row)。slug 形如 exp-xxxx / skl-xxxx / con-xxxx 或纯 id。"""
    for model in KIND_MODELS.values():
        row = (
            await db.execute(select(model).where((model.slug == slug) | (model.id == slug)))
        ).scalar_one_or_none()
        if row is not None:
            return model, row
    raise HTTPException(404, "条目不存在")


@router.get("/download")
async def download_package(slug: str, db: AsyncSession = Depends(get_db)):
    """下载安装包 zip（hub 兼容端点；bioagent install_skill 的 download 同形）。"""
    _model, row = await _download_by_slug(db, slug)
    if row.status != 1:
        raise HTTPException(404, "条目已停用")
    if not row.package_object:
        raise HTTPException(404, "该条目尚未上传安装包")
    blob = storage.get_package(row.package_object)
    row.usage_count = (row.usage_count or 0) + 1
    await db.commit()
    return Response(
        content=blob,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={row.slug}.zip"},
    )


@router.get("/skills/{slug}")
async def hub_skill_meta(slug: str, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    """hub 兼容元数据（bioagent install 链下载前探测用）。"""
    _model, row = await _download_by_slug(db, slug)
    if row.status != 1:
        raise HTTPException(404, "条目已停用")
    return {
        "skill": {
            "slug": row.slug,
            "displayName": row.name,
            "summary": row.description,
            "version": row.version,
            "downloads": row.usage_count,
        }
    }


@router.get("/packages/{kind}/{item_id}/download")
async def download_by_id(kind: str, item_id: str, db: AsyncSession = Depends(get_db)):
    model = kind_model(kind)
    row = (
        await db.execute(select(model).where(model.id == item_id))
    ).scalar_one_or_none()
    if row is None or row.status != 1:
        raise HTTPException(404, "条目不存在或已停用")
    if not row.package_object:
        raise HTTPException(404, "该条目尚未上传安装包")
    blob = storage.get_package(row.package_object)
    row.usage_count = (row.usage_count or 0) + 1
    await db.commit()
    return Response(
        content=blob,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename={row.slug}.zip"},
    )
