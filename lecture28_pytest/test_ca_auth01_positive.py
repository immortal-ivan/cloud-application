"""CA-AUTH-01, позитивный сценарий: GET /auth/me с действительным токеном (лекция 28, раздел 4).

Учебные учётные данные взяты из README (seed-пользователь student01, роль viewer).
Тест работает только с локальным стендом CA_BASE_URL (по умолчанию http://127.0.0.1:8080).
"""
import os

import httpx

BASE_URL = os.environ.get("CA_BASE_URL", "http://127.0.0.1:8080")
USERNAME = os.environ.get("CA_TEST_USER", "student01")
PASSWORD = os.environ.get("CA_TEST_PASSWORD", "Student#2026")
PROTECTED_FIELDS = ("password", "password_hash")


def _login(client: httpx.Client) -> str:
    response = client.post("/auth/login", json={"username": USERNAME, "password": PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_ca_auth01_me_with_valid_token_returns_200():
    with httpx.Client(base_url=BASE_URL, timeout=5.0) as client:
        token = _login(client)
        response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200
    body = response.json()
    assert body.get("username") == USERNAME
    for field in PROTECTED_FIELDS:
        assert field not in body
