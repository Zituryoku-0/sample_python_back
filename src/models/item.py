# models/item.py
# Rust の serde derive + struct 定義に対応する Pydantic スキーマ
# リクエスト/レスポンスのバリデーションを担当する

from pydantic import BaseModel, ConfigDict


# --- DB ORM モデル (SQLAlchemy) ---

from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.db.database import Base


class ItemOrm(Base):
    """items テーブルの ORM マッピング"""
    __tablename__ = "items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)


# --- Pydantic スキーマ (serde の struct に対応) ---

class ItemBase(BaseModel):
    name: str
    description: str | None = None


class ItemCreate(ItemBase):
    """POST リクエストボディ (Rust の CreateItemPayload に対応)"""
    pass


class ItemUpdate(BaseModel):
    """PATCH リクエストボディ (Rust の UpdateItemPayload に対応)"""
    name: str | None = None
    description: str | None = None


class ItemResponse(ItemBase):
    """レスポンス JSON (Rust の ItemResponse に対応)"""
    id: int

    # ORM モードを有効化 (SQLAlchemy モデルから直接変換)
    model_config = ConfigDict(from_attributes=True)
