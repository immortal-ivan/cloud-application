r"""ЛР48, HTTP-вариант (отклонение от методички).

Стенд запущен через compose.yaml без nginx/TLS, поэтому проверки идут по
HTTP на http://127.0.0.1:8080. TC-002 (HTTPS) и HTTPS-часть TC-003 в этом
файле не выполняются: статус BLOCKED, препятствие — отсутствие TLS на стенде.

Запуск (PowerShell или cmd, из корня репозитория):
  set CLOUDAPP_URL=http://127.0.0.1:8080
  .\.venv-test\Scripts\python.exe -m pytest tests/test_lr48_api_http.py -v
"""
import os

import httpx
import pytest


@pytest.fixture
def client():
    url = os.environ.get("CLOUDAPP_URL", "http://127.0.0.1:8080")
    with httpx.Client(
        base_url=url,
        timeout=10,
        trust_env=False,
        follow_redirects=False,
    ) as c:
        yield c


def test_tc001_status(client):
    response = client.get("/status")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_tc003_docs(client):
    response = client.get("/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "swagger-ui" in response.text.lower()


def test_tc003_openapi(client):
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert "openapi" in schema
    assert "/status" in schema["paths"]


def test_tc008_unauthenticated(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert "detail" in response.json()
