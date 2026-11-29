"""Черновик автотеста CA-AUTH-01 (лекция 28, раздел 4).

Требование: GET /auth/me без токена возвращает 401 и не раскрывает
данные пользователя. Ожидаемый код взят из app/routers/auth.py
(responses={401: "Токен не передан или недействителен"}).

Предусловие: стенд доступен по адресу CA_BASE_URL (по умолчанию
http://127.0.0.1:8080, как в лекции). Если стенд не запущен, тест
падает с ошибкой соединения - это не дефект авторизации.
"""
import os

import httpx

BASE_URL = os.environ.get("CA_BASE_URL", "http://127.0.0.1:8080")
PROTECTED_FIELDS = ("password", "password_hash", "token", "session_token")


def test_ca_auth01_me_without_token_returns_401():
    with httpx.Client(base_url=BASE_URL, timeout=5.0) as client:
        response = client.get("/auth/me")

    assert response.status_code == 401
    body = response.text.lower()
    for field in PROTECTED_FIELDS:
        assert field not in body
