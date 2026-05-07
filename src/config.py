# config.py
# Rust の dotenvy + 環境変数読み込みに対応
# Pydantic Settings で .env を型安全に読み込む

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # アプリケーション設定
    port: int = 3000
    frontend_origin: str = "http://localhost:5173"
    log_level: str = "INFO"

    # データベース設定 (sqlx の DATABASE_URL に対応)
    # 固定の認証情報をデフォルトに持たせず、環境変数で必須指定にする。
    # DATABASE_URL 未設定時は Settings 初期化時に ValidationError となる。
    database_url: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# シングルトンとしてアプリ全体で共有
settings = Settings()
