# sample_python_back

Rust (Axum + SQLx) バックエンドを FastAPI (Python) で再実装したサンプルプロジェクト。

## 技術スタック対応表

| Rust                    | Python                        |
|-------------------------|-------------------------------|
| Axum                    | FastAPI                       |
| tokio (async runtime)   | uvicorn + asyncio             |
| serde / serde_json      | Pydantic v2                   |
| sqlx + postgres         | SQLAlchemy (async) + asyncpg  |
| dotenvy                 | pydantic-settings + python-dotenv |
| tower-http (CORS)       | FastAPI CORSMiddleware        |
| tracing / tracing-subscriber | logging (標準ライブラリ)  |
| thiserror               | カスタム例外クラス (errors.py)|

## ディレクトリ構成

```
src/
├── main.py          # エントリーポイント (main.rs)
├── router.py        # ルーティング (axum::Router)
├── config.py        # 設定管理 (dotenvy)
├── errors.py        # エラー定義 (thiserror)
├── handlers/
│   └── item_handler.py   # ハンドラー関数 (axum handlers)
├── models/
│   └── item.py      # Pydantic スキーマ + ORM モデル (serde structs)
└── db/
    └── database.py  # DB接続プール (sqlx::PgPool)
```

## セットアップ

### 1. 依存パッケージのインストール（pyproject.toml ベース）

開発用途では、editable install + 開発用依存をまとめてインストールします。

```bash
pip install -e ".[dev]"
```

実行用途のみの場合は、通常インストールを使用します。

```bash
pip install .
```

### 2. 環境変数の設定

```bash
cp .env.example .env
# .env を編集してDBの接続情報などを設定
```

`DATABASE_URL` は必須です。未設定の場合、アプリ起動時に設定エラーで停止します。

### 3. PostgreSQL の起動（Dockerを使う場合）

```bash
docker run -d \
  --name postgres \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=mydatabase \
  -p 5432:5432 \
  postgres:16
```

### 4. サーバー起動

```bash
# プロジェクトルートから実行
uvicorn src.main:app --host 0.0.0.0 --port 3000 --reload
```

## ビルド（配布用wheel/sdist作成）

```bash
python -m build
```

## API エンドポイント

| メソッド | パス                  | 説明             |
|----------|----------------------|------------------|
| GET      | /health              | ヘルスチェック   |
| POST     | /login               | ログイン         |
| GET      | /api/v1/items/       | 全アイテム取得   |
| GET      | /api/v1/items/{id}   | 単一アイテム取得 |
| POST     | /api/v1/items/       | アイテム作成     |
| PATCH    | /api/v1/items/{id}   | アイテム更新     |
| DELETE   | /api/v1/items/{id}   | アイテム削除     |

Swagger UI: http://localhost:3000/docs
