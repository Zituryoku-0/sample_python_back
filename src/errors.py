# errors.py
# Rust の thiserror crate に対応するカスタム例外定義
# AppError enum の各バリアントをPython例外クラスとして表現する

from fastapi import Request
from fastapi.responses import JSONResponse


class AppError(Exception):
    """アプリケーション共通エラー基底クラス (Rust の AppError enum に対応)"""
    status_code: int = 500
    detail: str = "Internal server error"

    def __init__(self, detail: str | None = None):
        self.detail = detail or self.__class__.detail
        super().__init__(self.detail)


class NotFoundError(AppError):
    """リソースが見つからない場合のエラー"""
    status_code = 404
    detail = "Resource not found"


class BadRequestError(AppError):
    """リクエストが不正な場合のエラー"""
    status_code = 400
    detail = "Bad request"


class DatabaseError(AppError):
    """DB操作に失敗した場合のエラー (sqlx::Error に対応)"""
    status_code = 500
    detail = "Database error"


class InternalError(AppError):
    """予期しないサーバーエラー"""
    status_code = 500
    detail = "Internal server error"


# FastAPI の exception_handler に登録するハンドラー
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
    )
