import logging

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.models.login import LoginData, LoginRequest, LoginResponse, ResponseInfo

logger = logging.getLogger(__name__)
password_hasher = PasswordHasher()


def _verify_password(password: str, stored_hash: str) -> bool:
    try:
        return password_hasher.verify(stored_hash, password)
    except (InvalidHashError, VerificationError):
        return False


def _invalid_login_response() -> LoginResponse:
    return LoginResponse(
        responseInfo=ResponseInfo(code="404", message="not found"),
        data=LoginData(
            userId="",
            userName="",
            loginCheck=False,
            message="ユーザーIDもしくはパスワードが不正です。",
        ),
    )


async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
) -> JSONResponse:
    query = text(
        """
        SELECT
            userid AS user_id,
            username AS user_name,
            userpassword AS user_password
        FROM userinfo
        WHERE userid = :user_id
          AND delete_flg = FALSE
        """
    )

    result = await db.execute(query, {"user_id": payload.user_id})
    row = result.mappings().first()

    if row is None:
        body = _invalid_login_response()
        return JSONResponse(
            status_code=404,
            content=body.model_dump(by_alias=True),
        )

    stored_hash = str(row["user_password"]).strip()
    if not _verify_password(payload.password, stored_hash):
        body = _invalid_login_response()
        return JSONResponse(
            status_code=404,
            content=body.model_dump(by_alias=True),
        )

    body = LoginResponse(
        responseInfo=ResponseInfo(code="200", message="success"),
        data=LoginData(
            userId=str(row["user_id"]).strip(),
            userName=str(row["user_name"]).strip(),
            loginCheck=True,
            message="ログインに成功しました。",
        ),
    )
    return JSONResponse(
        status_code=200,
        content=body.model_dump(by_alias=True),
    )
