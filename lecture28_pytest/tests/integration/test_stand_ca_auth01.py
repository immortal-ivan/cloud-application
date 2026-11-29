"""Интеграционные тесты на работающем стенде Cloud Application (лекция 28, разделы 4-5).

Нужен запущенный стенд (docker compose up -d в корне cloud-application).
CA_BASE_URL по умолчанию http://127.0.0.1:8080. Учётные данные - учебные из README.
"""
import os

import httpx

BASE_URL = os.environ.get("CA_BASE_URL", "http://127.0.0.1:8080")
PROTECTED_FIELDS = ("password", "password_hash")


def _login(client, username, password):
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def test_ca_auth01_negative_without_token_returns_401():
    with httpx.Client(base_url=BASE_URL, timeout=5.0) as client:
        response = client.get("/auth/me")
    assert response.status_code == 401
    body = response.text.lower()
    for field in PROTECTED_FIELDS:
        assert field not in body


def test_ca_auth01_positive_with_token_returns_200():
    with httpx.Client(base_url=BASE_URL, timeout=5.0) as client:
        token = _login(client, "student01", "Student#2026")
        response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    body = response.json()
    assert body.get("username") == "student01"
    for field in PROTECTED_FIELDS:
        assert field not in body


def test_notification_forwarded_to_notification_service():
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        token = _login(client, "admin", "Admin#2026")
        response = client.post(
            "/integration/notifications",
            headers={"Authorization": f"Bearer {token}"},
            json={"recipient": "lecture28@example.com", "message": "Service created"},
        )
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["message"] == "Service created"
    assert body["status"]
