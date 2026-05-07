# handlers/item_handler.py
# Rust の axum ハンドラー関数に対応
# DB操作は SQLAlchemy ORM セッション経由で行う

import logging

from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.errors import DatabaseError, NotFoundError
from src.models.item import ItemCreate, ItemOrm, ItemResponse, ItemUpdate

logger = logging.getLogger(__name__)


async def get_items(
    db: AsyncSession = Depends(get_db),
) -> list[ItemResponse]:
    """
    全アイテム取得 (GET /items)
    Rust: async fn get_items(State(pool): State<PgPool>) -> ...
    """
    try:
        result = await db.execute(select(ItemOrm))
        items = result.scalars().all()
        logger.info("Fetched %d items", len(items))
        return [ItemResponse.model_validate(item) for item in items]
    except Exception as e:
        logger.error("Failed to fetch items: %s", e)
        raise DatabaseError(str(e))


async def get_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
) -> ItemResponse:
    """
    単一アイテム取得 (GET /items/{item_id})
    Rust: async fn get_item(Path(id): Path<i32>, State(pool): State<PgPool>) -> ...
    """
    try:
        item = await db.get(ItemOrm, item_id)
    except Exception as e:
        logger.error("DB error on get_item(%d): %s", item_id, e)
        raise DatabaseError(str(e))

    if item is None:
        raise NotFoundError(f"Item with id={item_id} not found")

    return ItemResponse.model_validate(item)


async def create_item(
    payload: ItemCreate,
    db: AsyncSession = Depends(get_db),
) -> ItemResponse:
    """
    アイテム作成 (POST /items)
    Rust: async fn create_item(Json(payload): Json<CreateItemPayload>, ...) -> ...
    """
    new_item = ItemOrm(name=payload.name, description=payload.description)
    db.add(new_item)
    try:
        await db.flush()   # ID を取得するために flush
        await db.refresh(new_item)
        logger.info("Created item id=%d", new_item.id)
    except Exception as e:
        logger.error("Failed to create item: %s", e)
        raise DatabaseError(str(e))

    return ItemResponse.model_validate(new_item)


async def update_item(
    item_id: int,
    payload: ItemUpdate,
    db: AsyncSession = Depends(get_db),
) -> ItemResponse:
    """
    アイテム更新 (PATCH /items/{item_id})
    Rust: async fn update_item(Path(id): Path<i32>, Json(payload): ...) -> ...
    """
    try:
        item = await db.get(ItemOrm, item_id)
    except Exception as e:
        raise DatabaseError(str(e))

    if item is None:
        raise NotFoundError(f"Item with id={item_id} not found")

    if payload.name is not None:
        item.name = payload.name
    if payload.description is not None:
        item.description = payload.description

    try:
        await db.flush()
        await db.refresh(item)
        logger.info("Updated item id=%d", item.id)
    except Exception as e:
        logger.error("Failed to update item: %s", e)
        raise DatabaseError(str(e))

    return ItemResponse.model_validate(item)


async def delete_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """
    アイテム削除 (DELETE /items/{item_id})
    Rust: async fn delete_item(Path(id): Path<i32>, ...) -> StatusCode
    """
    try:
        item = await db.get(ItemOrm, item_id)
    except Exception as e:
        raise DatabaseError(str(e))

    if item is None:
        raise NotFoundError(f"Item with id={item_id} not found")

    await db.delete(item)
    logger.info("Deleted item id=%d", item_id)

    return {"message": f"Item {item_id} deleted"}
