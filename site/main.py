"""Site 前台 API 应用入口

启动（在项目根目录执行）：
    python -m uvicorn main:app --app-dir site --host 0.0.0.0 --port 8100
"""

import asyncio
import importlib
import logging
import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

SITE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SITE_DIR.parent

# Windows 下 asyncpg 需要 SelectorEventLoop。
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

for search_path in (str(SITE_DIR), str(PROJECT_ROOT)):
    if search_path not in sys.path:
        sys.path.insert(0, search_path)

# 优先使用 site 独立配置；未提供时沿用项目数据库公共配置。
default_env_file = SITE_DIR / ".env"
if not default_env_file.is_file():
    default_env_file = PROJECT_ROOT / "admin" / ".env"
os.environ.setdefault("XAI_ENV_FILE", str(default_env_file))
# 前台沿用项目公共数据库配置，但附件表为已有的 form_attachments，
# 不能继承后台配置中的表名前缀。
os.environ["PG_PREFIX"] = ""

from framework import config
from framework.core.db import db, init_db
from framework.core.error_handler import (
    ErrorCategory,
    get_error_response_data,
    register_error_handlers,
)
from framework.core.logger import setup_logging

logger = logging.getLogger("site_api")


def _get_storage_dir() -> Path:
    """读取上传存储目录，并将相对路径按项目根目录解析。"""
    raw_path = config.get_str("SITE_UPLOAD_DIR", str(SITE_DIR / "storage"))
    storage_dir = Path(raw_path)
    if not storage_dir.is_absolute():
        storage_dir = PROJECT_ROOT / storage_dir
    return storage_dir.resolve()


def _get_cors_origins() -> list[str]:
    """兼容配置中的列表或逗号分隔字符串。"""
    default = (
        "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3010,"
        "http://127.0.0.1:3010,http://localhost:3011,http://127.0.0.1:3011,"
        "http://127.0.0.1:3020"
    )
    value: Any = config.get("SITE_CORS_ORIGINS", default)
    if isinstance(value, str):
        return [item.strip() for item in value.split(",") if item.strip()]
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    return [item.strip() for item in default.split(",")]


@asynccontextmanager
async def lifespan(app: FastAPI):
    """初始化日志、数据库连接池与上传目录。"""
    setup_logging(config.get_str("LOG_LEVEL", "INFO"))

    try:
        await init_db()
        logger.info("数据库连接池初始化完成")
    except Exception as exc:
        logger.warning("数据库初始化失败: %s", exc)

    storage_dir = _get_storage_dir()
    storage_dir.mkdir(parents=True, exist_ok=True)
    app.state.storage_dir = storage_dir
    logger.info("上传存储目录: %s", storage_dir)

    yield

    try:
        await db.close_pool()
        logger.info("数据库连接池已关闭")
    except Exception as exc:
        logger.warning("关闭数据库连接池失败: %s", exc)


app = FastAPI(
    title=config.get_str("SITE_APP_TITLE", "Site Front API"),
    description=config.get_str("SITE_APP_DESCRIPTION", "XAI Framework Site API"),
    version=config.get_str("SITE_APP_VERSION", "1.0.0"),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)


def register_local_routers() -> None:
    """自动注册 site 下符合 <module>/<module>_route.py 约定的路由。"""
    for item in SITE_DIR.iterdir():
        if not item.is_dir() or item.name.startswith("_"):
            continue

        route_file = item / f"{item.name}_route.py"
        if not route_file.is_file():
            continue

        module = importlib.import_module(f"{item.name}.{item.name}_route")
        router = getattr(module, "router", None)
        if router is None:
            logger.warning("路由模块 %s 未导出 router", module.__name__)
            continue

        app.include_router(router)
        logger.info("已注册路由: %s", module.__name__)


register_local_routers()
register_error_handlers(app)


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(request: Request, exc: RequestValidationError):
    """将 FastAPI 请求校验错误转换为框架统一错误结构。"""
    errors = [
        {
            "field": ".".join(
                str(part) for part in error.get("loc", []) if part not in ("body", "query", "path")
            ),
            "message": error.get("msg", "Invalid value."),
        }
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=400,
        content=get_error_response_data(400, "参数验证失败", errors, ErrorCategory.VALIDATION),
    )


@app.get("/", include_in_schema=False)
async def root():
    """返回服务基础信息。"""
    return {
        "message": "Welcome to Site Front API",
        "version": config.get_str("SITE_APP_VERSION", "1.0.0"),
        "docs": "/docs",
    }


@app.get("/health", tags=["运维"])
@app.post("/health", tags=["运维"])
async def health():
    """检查服务与数据库状态。"""
    try:
        await db.fetch_one("SELECT 1 AS ok", [])
        database = True
    except Exception:
        database = False

    return {
        "code": 200,
        "message": "success",
        "data": {
            "status": "ok" if database else "degraded",
            "database": database,
            "version": config.get_str("SITE_APP_VERSION", "1.0.0"),
        },
    }


if __name__ == "__main__":
    import uvicorn

    reload_enabled = config.get_bool("SITE_API_RELOAD", False)
    uvicorn.run(
        "main:app",
        host=config.get_str("SITE_API_HOST", "0.0.0.0"),
        port=config.get_int("SITE_API_PORT", 8100),
        reload=reload_enabled,
        reload_dirs=[str(SITE_DIR), str(PROJECT_ROOT / "framework")] if reload_enabled else None,
    )
