"""数据模型：开发者 / 专家 / 技能 / 连接器 / 管理员。

状态口径：1=正常 10=停用。专家类型：1=专家 2=专家团。
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, BigInteger, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Developer(Base):
    """开发者（注册登录，上传专家/技能/连接器）。"""

    __tablename__ = "developers"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)  # 登录名（唯一）
    nickname: Mapped[str] = mapped_column(String(64), default="")
    real_name: Mapped[str] = mapped_column(String(64), default="")
    password_hash: Mapped[str] = mapped_column(String(255))
    bio: Mapped[str] = mapped_column(Text, default="")
    email: Mapped[str] = mapped_column(String(255), default="")
    website: Mapped[str] = mapped_column(String(500), default="")
    phone: Mapped[str] = mapped_column(String(32), default="")
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[int] = mapped_column(Integer, default=1, index=True)  # 1 正常 10 停用
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)

    def to_dict(self, public: bool = False) -> dict:
        d = {
            "id": self.id,
            "username": self.username,
            "nickname": self.nickname,
            "bio": self.bio,
            "website": self.website,
            "status": self.status,
            "registered_at": self.registered_at.isoformat() if self.registered_at else None,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
        if not public:
            d.update({"real_name": self.real_name, "email": self.email, "phone": self.phone})
        return d


class _ItemMixin:
    """专家/技能/连接器共享字段。"""

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    # 安装/分享用唯一标识（默认 id 前 8 位，开发者可改）
    slug: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True)
    description: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list] = mapped_column(JSON, default=list)
    domain: Mapped[str] = mapped_column(String(100), default="")
    version: Mapped[str] = mapped_column(String(32), default="1.0.0")
    usage_count: Mapped[int] = mapped_column(BigInteger, default=0)
    developer_id: Mapped[str] = mapped_column(String(36), index=True)
    developer_name: Mapped[str] = mapped_column(String(64), default="")
    sample_prompts: Mapped[list] = mapped_column(JSON, default=list)  # 示例提示词（多个）
    install_url: Mapped[str] = mapped_column(String(1000), default="")
    price: Mapped[float] = mapped_column(Float, default=0.0)  # 0=免费
    status: Mapped[int] = mapped_column(Integer, default=1, index=True)  # 1 正常 10 停用
    # 安装包（MinIO 对象名；空=未上传包）
    package_object: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)

    def base_dict(self) -> dict:
        return {
            "id": self.id,
            "slug": self.slug,
            "name": self.name,
            "description": self.description,
            "tags": self.tags or [],
            "domain": self.domain,
            "version": self.version,
            "usage_count": self.usage_count,
            "developer_id": self.developer_id,
            "developer_name": self.developer_name,
            "sample_prompts": self.sample_prompts or [],
            "install_url": self.install_url,
            "price": self.price,
            "status": self.status,
            "has_package": bool(self.package_object),
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Expert(_ItemMixin, Base):
    """专家（expert_type：1=专家 2=专家团）。"""

    __tablename__ = "experts"

    expert_type: Mapped[int] = mapped_column(Integer, default=1)

    def to_dict(self) -> dict:
        return {**self.base_dict(), "expert_type": self.expert_type}


class Skill(_ItemMixin, Base):
    __tablename__ = "skills"

    def to_dict(self) -> dict:
        return self.base_dict()


class Connector(_ItemMixin, Base):
    __tablename__ = "connectors"

    config: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # 配置 JSON

    def to_dict(self) -> dict:
        return {**self.base_dict(), "config": self.config or {}}


class Admin(Base):
    """管理后台账号（首个为启动种子，env 可配；其余后台创建）。"""

    __tablename__ = "admins"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    nickname: Mapped[str] = mapped_column(String(64), default="")
    email: Mapped[str] = mapped_column(String(255), default="")
    # RBAC 角色码（roles.code；super=内置超管全通）
    role: Mapped[str] = mapped_column(String(64), default="super", index=True)
    status: Mapped[int] = mapped_column(Integer, default=1, index=True)  # 1 正常 10 停用
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "nickname": self.nickname,
            "email": self.email,
            "role": self.role,
            "status": self.status,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Role(Base):
    """RBAC 角色（permissions = 权限码 JSON 数组；super 内置全通不落库）。"""

    __tablename__ = "roles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(64))
    description: Mapped[str] = mapped_column(String(500), default="")
    permissions: Mapped[list] = mapped_column(JSON, default=list)
    is_builtin: Mapped[bool] = mapped_column(Integer, default=0)  # 1=内置角色禁删
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "code": self.code,
            "name": self.name,
            "description": self.description,
            "permissions": self.permissions or [],
            "is_builtin": self.is_builtin,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class AdminLog(Base):
    """管理员操作日志（日志管理：谁在何时对什么做了什么）。"""

    __tablename__ = "admin_logs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    admin_id: Mapped[str] = mapped_column(String(36), index=True)
    username: Mapped[str] = mapped_column(String(64), index=True)
    action: Mapped[str] = mapped_column(String(64), index=True)  # create/update/delete/status/reset_pwd/login/mail_test…
    target_type: Mapped[str] = mapped_column(String(32), default="", index=True)  # expert/skill/connector/developer/admin/role
    target_id: Mapped[str] = mapped_column(String(64), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    ip: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "admin_id": self.admin_id,
            "username": self.username,
            "action": self.action,
            "target_type": self.target_type,
            "target_id": self.target_id,
            "detail": self.detail,
            "ip": self.ip,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class LoginLog(Base):
    """登录日志（开发者/管理员，成功与失败都记）。"""

    __tablename__ = "login_logs"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    subject_type: Mapped[str] = mapped_column(String(16), index=True)  # developer | admin
    username: Mapped[str] = mapped_column(String(64), index=True)
    success: Mapped[int] = mapped_column(Integer, default=1, index=True)  # 1 成功 0 失败
    reason: Mapped[str] = mapped_column(String(255), default="")
    ip: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, index=True)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "subject_type": self.subject_type,
            "username": self.username,
            "success": self.success,
            "reason": self.reason,
            "ip": self.ip,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class EmailCode(Base):
    """邮件验证码（忘记密码重置；10 分钟有效，一次性）。"""

    __tablename__ = "email_codes"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), index=True)
    code: Mapped[str] = mapped_column(String(8))
    purpose: Mapped[str] = mapped_column(String(32), default="reset_pwd", index=True)
    used: Mapped[int] = mapped_column(Integer, default=0)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
