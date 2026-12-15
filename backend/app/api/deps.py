"""API 公共助手：客户端 IP 提取、管理员操作日志。"""

from __future__ import annotations

from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Admin, AdminLog


def client_ip(req: Request) -> str:
    """反向代理后的真实 IP（x-forwarded-for 首跳），兜底直连地址。"""
    return req.headers.get("x-forwarded-for", "").split(",")[0].strip() or (req.client.host if req.client else "")


async def write_admin_log(
    db: AsyncSession,
    admin: Admin,
    action: str,
    target_type: str = "",
    target_id: str = "",
    detail: str = "",
    ip: str = "",
) -> None:
    """管理员操作日志（与业务同事务，调用方负责 commit）。"""
    db.add(AdminLog(
        admin_id=admin.id, username=admin.username, action=action,
        target_type=target_type, target_id=target_id,
        detail=detail[:2000], ip=ip,
    ))
