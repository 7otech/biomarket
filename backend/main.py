"""BioAgent 应用市场后端（专家/技能/连接器）。"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db
from app.core.seed import seed_all

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await seed_all()
    yield


app = FastAPI(title="BioAgent 应用市场", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """未捕获异常兜底：记堆栈，对客户端返回统一 JSON（不泄露内部细节）。"""
    logger.error("unhandled: %s %s", request.method, request.url.path, exc_info=True)
    return JSONResponse(status_code=500, content={"detail": "服务器内部错误"})


from app.api.v1 import admin, admin_ops, catalog, dev_items, developers  # noqa: E402

# developers（/developers/me 等具名路由）必须先于 catalog 的 /developers/{dev_id} 泛化路由，
# 否则 GET /developers/me 被当作 dev_id='me' 的开发者公开页 → 404
app.include_router(developers.router, prefix="/api/v1")
app.include_router(catalog.router, prefix="/api/v1")
app.include_router(dev_items.router, prefix="/api/v1")
# admin_ops（dashboard/admins/roles/logs/mail 等具名路由）必须先于 admin 的 /{table} 泛化路由
app.include_router(admin_ops.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")


@app.get("/api/v1/health")
async def health() -> dict:
    return {"ok": True, "service": "biomarket"}
