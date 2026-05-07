# db/database.py
# Rust の sqlx::PgPool に対応する非同期 PostgreSQL 接続プール管理

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.config import settings

# 非同期エンジン作成 (sqlx::PgPool::connect に対応)
engine = create_async_engine(
    settings.database_url,
    echo=False,        # SQLログ出力 (RUST_LOG=debug 相当)
    pool_size=10,      # 接続プールサイズ
    max_overflow=20,
)

# セッションファクトリ (sqlx の acquire() に対応)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """全 ORM モデルの基底クラス"""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI の Depends で使用するDBセッション提供関数。
    Rust における `State<PgPool>` の注入に相当する。
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
