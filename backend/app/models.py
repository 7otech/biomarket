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
    """管理后台账号（启动种子，env 可配）。"""

    __tablename__ = "admins"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_uuid)
    username: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now, onupdate=_now)
