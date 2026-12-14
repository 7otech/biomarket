"""MinIO 存储：安装包对象（bucket 启动幂等创建）。"""

from __future__ import annotations

import io
import logging

from minio import Minio

from app.core.config import settings

logger = logging.getLogger(__name__)

_client: Minio | None = None


def get_client() -> Minio:
    global _client
    if _client is None:
        _client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
    return _client


def ensure_bucket() -> None:
    c = get_client()
    try:
        if not c.bucket_exists(settings.minio_bucket):
            c.make_bucket(settings.minio_bucket)
            logger.info("minio bucket created: %s", settings.minio_bucket)
    except Exception:
        logger.warning("ensure_bucket failed", exc_info=True)


def put_package(object_name: str, data: bytes) -> None:
    get_client().put_object(
        settings.minio_bucket, object_name, io.BytesIO(data), len(data),
        content_type="application/zip",
    )


def get_package(object_name: str) -> bytes:
    resp = get_client().get_object(settings.minio_bucket, object_name)
    try:
        return resp.read()
    finally:
        resp.close()
        resp.release_conn()


def remove_package(object_name: str) -> None:
    try:
        get_client().remove_object(settings.minio_bucket, object_name)
    except Exception:
        pass
