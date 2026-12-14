"""应用市场配置（环境变量驱动）。"""

from __future__ import annotations

import os


class Settings:
    # 数据库（独立 postgres 容器；也可指向外部实例）
    database_url: str = os.environ.get(
        "DATABASE_URL",
        "postgresql+asyncpg://biomarket:biomarket_pass@biomarket-postgres:5432/biomarket",
    )
    # MinIO（包文件存储，独立 bucket）
    minio_endpoint: str = os.environ.get("MINIO_ENDPOINT", "biomarket-minio:9000")
    minio_access_key: str = os.environ.get("MINIO_ACCESS_KEY", "biomarket")
    minio_secret_key: str = os.environ.get("MINIO_SECRET_KEY", "biomarket_minio_pass")
    minio_bucket: str = os.environ.get("MINIO_BUCKET", "biomarket")
    minio_secure: bool = os.environ.get("MINIO_SECURE", "false").lower() == "true"
    # JWT
    jwt_secret: str = os.environ.get("JWT_SECRET", "biomarket-dev-secret-change-me")
    jwt_expire_hours: int = int(os.environ.get("JWT_EXPIRE_HOURS", "72"))
    # 管理后台账号（启动种子）
    admin_username: str = os.environ.get("BIOMARKET_ADMIN_USERNAME", "admin")
    admin_password: str = os.environ.get("BIOMARKET_ADMIN_PASSWORD", "biomarket_admin123")
    # 市场公开访问地址（安装链接/分享链接拼接）
    public_url: str = os.environ.get("BIOMARKET_PUBLIC_URL", "http://localhost:5194")


settings = Settings()
