from collections.abc import AsyncGenerator

from fastapi.testclient import TestClient

from src.db.database import get_db
from src.main import create_app


class _FakeMappingResult:
    def __init__(self, row: dict | None):
        self._row = row

    def first(self) -> dict | None:
        return self._row


class _FakeExecuteResult:
    def __init__(self, row: dict | None):
        self._row = row

    def mappings(self) -> _FakeMappingResult:
        return _FakeMappingResult(self._row)


class _FakeSession:
    def __init__(self, row: dict | None):
        self._row = row

    async def execute(self, _query, _params) -> _FakeExecuteResult:
        return _FakeExecuteResult(self._row)


def _create_test_client(row: dict | None) -> TestClient:
    app = create_app()

    async def override_get_db() -> AsyncGenerator[_FakeSession, None]:
        yield _FakeSession(row)

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_login_success(monkeypatch) -> None:
    from src.handlers import login_handler

    monkeypatch.setattr(login_handler, "_verify_password", lambda _p, _h: True)
    client = _create_test_client(
        {
            "user_id": "test-user",
            "user_name": "Test User",
            "user_password": "dummy-hash",
        }
    )

    response = client.post(
        "/login",
        json={"userId": "test-user", "password": "correct-password"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "responseInfo": {"code": "200", "message": "success"},
        "data": {
            "userId": "test-user",
            "userName": "Test User",
            "loginCheck": True,
            "message": "ログインに成功しました。",
        },
    }


def test_login_not_found() -> None:
    client = _create_test_client(None)

    response = client.post(
        "/login",
        json={"userId": "unknown-user", "password": "any-password"},
    )

    assert response.status_code == 404
    assert response.json() == {
        "responseInfo": {"code": "404", "message": "not found"},
        "data": {
            "userId": "",
            "userName": "",
            "loginCheck": False,
            "message": "ユーザーIDもしくはパスワードが不正です。",
        },
    }


def test_login_password_mismatch(monkeypatch) -> None:
    from src.handlers import login_handler

    monkeypatch.setattr(login_handler, "_verify_password", lambda _p, _h: False)
    client = _create_test_client(
        {
            "user_id": "test-user",
            "user_name": "Test User",
            "user_password": "dummy-hash",
        }
    )

    response = client.post(
        "/login",
        json={"userId": "test-user", "password": "wrong-password"},
    )

    assert response.status_code == 404
    assert response.json() == {
        "responseInfo": {"code": "404", "message": "not found"},
        "data": {
            "userId": "",
            "userName": "",
            "loginCheck": False,
            "message": "ユーザーIDもしくはパスワードが不正です。",
        },
    }
