"""Интеграционная проверка: POST /integration/notifications через работающий стенд (лекция 28, раздел 5).

Для записи уведомления нужна роль с правом services.write (учётная запись administrator из README).
Тест подтверждает реальный путь Cloud Application -> Notification Service. Если сервис недоступен,
тест покажет 502/503/504, а не скроет проблему.
"""
import os

import httpx

BASE_URL = os.environ.get("CA_BASE_URL", "http://127.0.0.1:8080")
USERNAME = os.environ.get("CA_ADMIN_USER", "admin")
PASSWORD = os.environ.get("CA_ADMIN_PASSWORD", "Admin#2026")


def test_notification_forwarded_to_notification_service():
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        login = client.post("/auth/login", json={"username": USERNAME, "password": PASSWORD})
        assert login.status_code == 200, login.text
        token = login.json()["access_token"]

        response = client.post(
            "/integration/notifications",
            headers={"Authorization": f"Bearer {token}"},
            json={"recipient": "lecture28@example.com", "message": "Service created"},
        )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["message"] == "Service created"
    assert body["status"]
