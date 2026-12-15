"""管理后台：仪表盘、管理员管理、RBAC 角色、日志、邮件配置、开发者密码重置。

权限模型见 app.core.security（super 全通；其余按角色权限码）。
"""

from __future__ import annotations

import secrets
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    ALL_PERMS,
    PERMISSIONS,
    BUILTIN_ROLES,
    TABLE_PERM,
    create_token,
    get_current_admin,
    hash_password,
    invalidate_role_cache,
    perm_dependency,
    require_perm_async,
    verify_password,
)
from app.models import (
    Admin,
    AdminLog,
    Connector,
    Developer,
    Expert,
    LoginLog,
    Role,
    Skill,
)
from app.services import mailer

router = APIRouter(prefix="/admin", tags=["admin"])


def _ip(req: Request) -> str:
    return req.headers.get("x-forwarded-for", "").split(",")[0].strip() or (req.client.host if req.client else "")


async def _log(db: AsyncSession, admin: Admin, action: str, target_type: str = "",
               target_id: str = "", detail: str = "", ip: str = "") -> None:
    """管理员操作日志（与业务同事务）。"""
    db.add(AdminLog(admin_id=admin.id, username=admin.username, action=action,
                    target_type=target_type, target_id=target_id,
                    detail=detail[:2000], ip=ip))


# ─── 登录 ──────────────────────────────────────────────────

class AdminLogin(BaseModel):
    username: str
    password: str


@router.post("/login")
async def admin_login(body: AdminLogin, request: Request, db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    ip = _ip(request)
    admin = (
        await db.execute(select(Admin).where(Admin.username == body.username.strip()))
    ).scalar_one_or_none()
    if admin is None or not verify_password(body.password, admin.password_hash):
        db.add(LoginLog(subject_type="admin", username=body.username.strip(), success=0,
                        reason="用户名或密码错误", ip=ip))
        await db.commit()
        raise HTTPException(401, "用户名或密码错误")
    if admin.status != 1:
        db.add(LoginLog(subject_type="admin", username=admin.username, success=0,
                        reason="账号已停用", ip=ip))
        await db.commit()
        raise HTTPException(403, "账号已停用")
    admin.last_login_at = datetime.now(timezone.utc)
    db.add(LoginLog(subject_type="admin", username=admin.username, success=1, ip=ip))
    await db.commit()
    from app.core.security import admin_perms

    return {
        "token": create_token(admin.id, "admin"),
        "username": admin.username,
        "nickname": admin.nickname,
        "role": admin.role,
        "permissions": sorted(await admin_perms(db, admin)),
    }


@router.get("/me")
async def admin_me(admin: Admin = Depends(get_current_admin), db: AsyncSession = Depends(get_db)) -> dict[str, Any]:
    from app.core.security import admin_perms

    return {**admin.to_dict(), "permissions": sorted(await admin_perms(db, admin))}


class ChangePwd(BaseModel):
    old_password: str
    new_password: str


@router.post("/me/password")
async def change_my_password(
    body: ChangePwd,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    if not verify_password(body.old_password, admin.password_hash):
        raise HTTPException(400, "原密码错误")
    if len(body.new_password) < 6:
        raise HTTPException(400, "新密码至少 6 位")
    admin.password_hash = hash_password(body.new_password)
    await _log(db, admin, "change_pwd", "admin", admin.id, "自助修改密码", _ip(request))
    await db.commit()
    return {"ok": True}


# ─── 概览仪表盘 ────────────────────────────────────────────

@router.get("/dashboard")
async def dashboard(
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "system.dashboard.view")
    counts = {}
    for name, model in (("developers", Developer), ("experts", Expert), ("skills", Skill), ("connectors", Connector), ("admins", Admin)):
        total = (await db.execute(select(func.count()).select_from(model))).scalar() or 0
        active = (await db.execute(select(func.count()).select_from(model).where(model.status == 1))).scalar() or 0
        counts[name] = {"total": total, "active": active}
    downloads = (
        (await db.execute(select(func.coalesce(func.sum(Expert.usage_count), 0)))).scalar() or 0
    ) + (
        (await db.execute(select(func.coalesce(func.sum(Skill.usage_count), 0)))).scalar() or 0
    ) + (
        (await db.execute(select(func.coalesce(func.sum(Connector.usage_count), 0)))).scalar() or 0
    )
    latest_items = []
    for model in (Expert, Skill, Connector):
        for r in (await db.execute(select(model).order_by(model.created_at.desc()).limit(3))).scalars().all():
            latest_items.append(r.to_dict())
    latest_items.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return {"counts": counts, "downloads_total": int(downloads), "latest_items": latest_items[:6]}


# ─── 管理员管理（user.admin.manage） ───────────────────────

class AdminCreate(BaseModel):
    username: str
    password: str
    nickname: str = ""
    email: str = ""
    role: str = "viewer"


class AdminUpdate(BaseModel):
    nickname: str | None = None
    email: str | None = None
    role: str | None = None
    status: int | None = None


@router.get("/admins")
async def list_admins(
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.admin.manage")
    rows = (await db.execute(select(Admin).order_by(Admin.created_at))).scalars().all()
    return {"items": [r.to_dict() for r in rows], "total": len(rows)}


@router.post("/admins", status_code=201)
async def create_admin(
    body: AdminCreate,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.admin.manage")
    username = body.username.strip()
    if len(username) < 3:
        raise HTTPException(400, "用户名至少 3 个字符")
    if len(body.password) < 6:
        raise HTTPException(400, "密码至少 6 位")
    if body.role != "super" and (
        await db.execute(select(Role.id).where(Role.code == body.role))
    ).scalar_one_or_none() is None:
        raise HTTPException(400, f"角色不存在：{body.role}")
    exists = (
        await db.execute(select(Admin.id).where(Admin.username == username))
    ).scalar_one_or_none()
    if exists:
        raise HTTPException(409, "用户名已存在")
    row = Admin(username=username, password_hash=hash_password(body.password),
                nickname=body.nickname, email=body.email, role=body.role)
    db.add(row)
    await _log(db, admin, "create", "admin", username, f"创建管理员（角色 {body.role}）", _ip(request))
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.put("/admins/{admin_id}")
async def update_admin(
    admin_id: str,
    body: AdminUpdate,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.admin.manage")
    row = (await db.execute(select(Admin).where(Admin.id == admin_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "管理员不存在")
    data = body.model_dump(exclude_unset=True)
    if "status" in data and row.id == admin.id and data["status"] != 1:
        raise HTTPException(400, "不能停用自己")
    if "role" in data and row.id == admin.id and data["role"] != "super" and admin.role == "super":
        raise HTTPException(400, "超管不能降级自己")
    for k, v in data.items():
        if k in ("nickname", "email", "role", "status"):
            setattr(row, k, v)
    await _log(db, admin, "update", "admin", row.username, f"更新管理员：{sorted(data.keys())}", _ip(request))
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.post("/admins/{admin_id}/password")
async def reset_admin_password(
    admin_id: str,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.admin.manage")
    row = (await db.execute(select(Admin).where(Admin.id == admin_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "管理员不存在")
    new_pwd = secrets.token_urlsafe(9)
    row.password_hash = hash_password(new_pwd)
    await _log(db, admin, "reset_pwd", "admin", row.username, "重置管理员密码", _ip(request))
    await db.commit()
    if row.email:
        mailer.send_mail(row.email, "【BioAgent 应用市场】管理员密码已重置",
                         f"您好 {row.nickname or row.username}：\n\n您的管理后台密码已被管理员重置，新密码：{new_pwd}\n请登录后及时修改。")
    return {"ok": True, "new_password": new_pwd}


# ─── 角色权限（user.rbac.manage） ─────────────────────────

@router.get("/roles/catalog")
async def perm_catalog(_: Admin = Depends(get_current_admin)) -> dict[str, Any]:
    return {"groups": PERMISSIONS, "all": sorted(ALL_PERMS)}


@router.get("/roles")
async def list_roles(
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.rbac.manage")
    rows = (await db.execute(select(Role).order_by(Role.created_at))).scalars().all()
    return {"items": [r.to_dict() for r in rows], "total": len(rows)}


class RoleUpsert(BaseModel):
    code: str | None = None
    name: str
    description: str = ""
    permissions: list[str] = []


@router.post("/roles", status_code=201)
async def create_role(
    body: RoleUpsert,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.rbac.manage")
    code = (body.code or body.name).strip().lower()
    if not code or code == "super":
        raise HTTPException(400, "角色码非法（super 为内置保留）")
    if (await db.execute(select(Role.id).where(Role.code == code))).scalar_one_or_none():
        raise HTTPException(409, "角色码已存在")
    perms = [p for p in body.permissions if p in ALL_PERMS]
    row = Role(code=code, name=body.name.strip(), description=body.description, permissions=perms)
    db.add(row)
    await _log(db, admin, "create", "role", code, f"创建角色（{len(perms)} 项权限）", _ip(request))
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.put("/roles/{role_id}")
async def update_role(
    role_id: str,
    body: RoleUpsert,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.rbac.manage")
    row = (await db.execute(select(Role).where(Role.id == role_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "角色不存在")
    row.name = body.name.strip() or row.name
    row.description = body.description
    row.permissions = [p for p in body.permissions if p in ALL_PERMS]
    invalidate_role_cache(row.code)
    await _log(db, admin, "update", "role", row.code, "更新角色权限", _ip(request))
    await db.commit()
    await db.refresh(row)
    return row.to_dict()


@router.delete("/roles/{role_id}", status_code=204)
async def delete_role(
    role_id: str,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    await require_perm_async(db, admin, "user.rbac.manage")
    row = (await db.execute(select(Role).where(Role.id == role_id))).scalar_one_or_none()
    if row is None:
        raise HTTPException(404, "角色不存在")
    if row.is_builtin:
        raise HTTPException(400, "内置角色不可删除")
    in_use = (await db.execute(select(func.count()).select_from(Admin).where(Admin.role == row.code))).scalar()
    if in_use:
        raise HTTPException(400, f"仍有 {in_use} 个管理员使用该角色，先改绑")
    await _log(db, admin, "delete", "role", row.code, "删除角色", _ip(request))
    await db.delete(row)
    await db.commit()
    return None


# ─── 开发者密码重置（user.developer.manage） ───────────────

@router.post("/developers/{dev_id}/password")
async def reset_developer_password(
    dev_id: str,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "user.developer.manage")
    dev = (await db.execute(select(Developer).where(Developer.id == dev_id))).scalar_one_or_none()
    if dev is None:
        raise HTTPException(404, "开发者不存在")
    new_pwd = secrets.token_urlsafe(9)
    dev.password_hash = hash_password(new_pwd)
    await _log(db, admin, "reset_pwd", "developer", dev.username, "重置开发者密码", _ip(request))
    await db.commit()
    mailed = False
    if dev.email:
        mailed = mailer.send_mail(
            dev.email, "【BioAgent 应用市场】开发者密码已重置",
            f"您好 {dev.nickname or dev.username}：\n\n您的开发者账号密码已被管理员重置，新密码：{new_pwd}\n请登录后及时修改。")
    return {"ok": True, "new_password": new_pwd, "mailed": mailed}


# ─── 日志管理（system.log.view） ───────────────────────────

@router.get("/logs/admin")
async def admin_logs(
    q: str = Query(""),
    action: str = Query(""),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "system.log.view")
    stmt = select(AdminLog)
    if q:
        stmt = stmt.where(AdminLog.username.like(f"%{q}%") | AdminLog.detail.like(f"%{q}%"))
    if action:
        stmt = stmt.where(AdminLog.action == action)
    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
    rows = (await db.execute(stmt.order_by(AdminLog.id.desc()).offset((page - 1) * size).limit(size))).scalars().all()
    return {"items": [r.to_dict() for r in rows], "total": total, "page": page, "size": size}


@router.get("/logs/login")
async def login_logs(
    q: str = Query(""),
    subject_type: str = Query(""),
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=200),
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "system.log.view")
    stmt = select(LoginLog)
    if q:
        stmt = stmt.where(LoginLog.username.like(f"%{q}%"))
    if subject_type:
        stmt = stmt.where(LoginLog.subject_type == subject_type)
    total = (await db.execute(select(func.count()).select_from(stmt.subquery()))).scalar() or 0
    rows = (await db.execute(stmt.order_by(LoginLog.id.desc()).offset((page - 1) * size).limit(size))).scalars().all()
    return {"items": [r.to_dict() for r in rows], "total": total, "page": page, "size": size}


# ─── 邮件配置（system.mail.manage） ────────────────────────

@router.get("/mail/config")
async def mail_config(
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "system.mail.manage")
    return mailer.smtp_config_dict()


class MailTest(BaseModel):
    to: str


@router.post("/mail/test")
async def mail_test(
    body: MailTest,
    request: Request,
    admin: Admin = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
) -> dict[str, Any]:
    await require_perm_async(db, admin, "system.mail.manage")
    ok = mailer.send_mail(body.to, "【BioAgent 应用市场】邮件配置测试",
                          "这是一封测试邮件：SMTP 配置工作正常。")
    await _log(db, admin, "mail_test", "", "", f"测试发送至 {body.to}：{'成功' if ok else '失败'}", _ip(request))
    await db.commit()
    if not ok:
        raise HTTPException(500, "发送失败（SMTP 未配置或连接异常），详见后端日志")
    return {"ok": True}
