# router.py
# Rust の axum::Router に対応するルーティング定義
# 各ハンドラーをパスとHTTPメソッドに紐付ける

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from src.handlers.login_handler import login
from src.handlers.item_handler import (
    create_item,
    delete_item,
    get_item,
    get_items,
    update_item,
)
from src.models.item import ItemResponse

# --- ヘルスチェックルーター ---
health_router = APIRouter(tags=["health"])
login_router = APIRouter(tags=["auth"])


@health_router.get("/health")
async def health_check() -> JSONResponse:
    """
    ヘルスチェックエンドポイント
    Rust: .route("/health", get(health_check))
    """
    return JSONResponse(content={"status": "ok"})


login_router.add_api_route(
    "/login",
    login,
    methods=["POST"],
    summary="ログイン",
)


# --- Items ルーター ---
# Rust: Router::new().nest("/items", items_router())
items_router = APIRouter(prefix="/items", tags=["items"])

items_router.add_api_route(
    "/",
    get_items,
    methods=["GET"],
    response_model=list[ItemResponse],
    summary="全アイテム取得",
)

items_router.add_api_route(
    "/{item_id}",
    get_item,
    methods=["GET"],
    response_model=ItemResponse,
    summary="単一アイテム取得",
)

items_router.add_api_route(
    "/",
    create_item,
    methods=["POST"],
    response_model=ItemResponse,
    status_code=201,
    summary="アイテム作成",
)

items_router.add_api_route(
    "/{item_id}",
    update_item,
    methods=["PATCH"],
    response_model=ItemResponse,
    summary="アイテム更新",
)

items_router.add_api_route(
    "/{item_id}",
    delete_item,
    methods=["DELETE"],
    status_code=200,
    summary="アイテム削除",
)
