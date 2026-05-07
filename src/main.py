# main.py
# Rust の main.rs に対応するエントリーポイント
# tracing_subscriber の初期化、CORS設定、ルーター組み立て、サーバー起動を行う

import logging

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.errors import AppError, app_error_handler
from src.router import health_router, items_router, login_router

# --- ロギング設定 (tracing_subscriber に対応) ---
# Rust: tracing_subscriber::fmt::init()
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """
    FastAPI アプリケーションファクトリ。
    Rust の axum::Router の組み立てに対応する。
    """
    app = FastAPI(
        title="Sample Python Backend",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # --- CORS ミドルウェア (tower-http の CorsLayer に対応) ---
    # Rust: CorsLayer::new().allow_origin(...)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_origin],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # --- エラーハンドラー登録 (thiserror の IntoResponse に対応) ---
    app.add_exception_handler(AppError, app_error_handler)  # type: ignore[arg-type]

    # --- ルーター登録 (axum の .merge() / .nest() に対応) ---
    # Rust: Router::new().merge(health_router()).nest("/api/v1", items_router())
    app.include_router(health_router)
    app.include_router(login_router)
    app.include_router(items_router, prefix="/api/v1")

    logger.info("Application created. CORS origin: %s", settings.frontend_origin)
    return app


app = create_app()


if __name__ == "__main__":
    # Rust: tokio::main + axum::serve に対応
    logger.info("Starting server on port %d", settings.port)
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=False,  # 本番では False
        log_level=settings.log_level.lower(),
    )
