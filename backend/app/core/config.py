"""应用市场配置（pydantic-settings：环境变量 + .env 文件驱动）。"""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """全部配置项均有开发默认值；生产经环境变量（或 biomarket/.env → compose）覆盖。"""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # 数据库（独立 postgres 容器；也可指向外部实例）
    database_url: str = "postgresql+asyncpg://biomarket:biomarket_pass@biomarket-postgres:5432/biomarket"
    # MinIO（包文件存储，独立 bucket）
    minio_endpoint: str = "biomarket-minio:9000"
    minio_access_key: str = "biomarket"
    minio_secret_key: str = "biomarket_minio_pass"
    minio_bucket: str = "biomarket"
    minio_secure: bool = False
    # JWT
    jwt_secret: str = "biomarket-dev-secret-change-me"
    jwt_expire_hours: int = 72
    # 管理后台账号（启动种子）
    admin_username: str = Field("admin", validation_alias="BIOMARKET_ADMIN_USERNAME")
    admin_password: str = Field("biomarket_admin123", validation_alias="BIOMARKET_ADMIN_PASSWORD")
    # 市场公开访问地址（安装链接/分享链接拼接）
    public_url: str = Field("http://localhost:5194", validation_alias="BIOMARKET_PUBLIC_URL")
    # CORS（逗号分隔；默认全放开，生产建议收敛到门户域名）
    cors_origins: str = "*"
    # SMTP（腾讯企业邮 SSL 465；不配置则发信静默跳过）
    smtp_host: str = "smtp.exmail.qq.com"
    smtp_port: int = 465
    smtp_user: str = ""
    smtp_pass: str = ""
    smtp_from: str = ""  # 缺省 = smtp_user
    error_notify_to: str = ""

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()] or ["*"]


settings = Settings()
