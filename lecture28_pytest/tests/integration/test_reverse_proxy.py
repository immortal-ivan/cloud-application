"""Проверка CA-AUTH-01 через учебный reverse proxy (лекция 28, раздел 5).

Прокси публикуется на CA_PROXY_URL (по умолчанию http://127.0.0.1:8081), запускается из proxy/.
Проверяем, что ответы через прокси совпадают с ожидаемым контрактом: 401 без токена, 200 с токеном.
"""
import os

import httpx

PROXY_URL = os.environ.get("CA_PROXY_URL", "http://127.0.0.1:8081")


def test_proxy_me_without_token_returns_401():
    with httpx.Client(base_url=PROXY_URL, timeout=5.0) as client:
        response = client.get("/auth/me")
    assert response.status_code == 401


def test_proxy_me_with_token_returns_200():
    with httpx.Client(base_url=PROXY_URL, timeout=5.0) as client:
        login = client.post("/auth/login", json={"username": "student01", "password": "Student#2026"})
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]
        response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json().get("username") == "student01"
