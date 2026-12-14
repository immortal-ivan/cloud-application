"""ЛР48: автоматизированные проверки HTTPS API Cloud Application (pytest + httpx).

Запуск (PowerShell, из корня репозитория):
  $env:CLOUDAPP_URL = "https://cloudapp.test"
  $env:CLOUDAPP_CA  = "$env:USERPROFILE\\Downloads\\cloudapp-lab-ca.crt"
  .\\.venv-test\\Scripts\\python.exe -m pytest tests/test_lr48_api.py -v

Ожидания взяты из методички ЛР48. Если фактический контракт отличается,
исправляйте ожидание до первого запуска и фиксируйте причину в отчёте.
"""
import os
import ssl

import httpx
import pytest


@pytest.fixture
def client():
    url = os.environ["CLOUDAPP_URL"]
    ca = os.environ["CLOUDAPP_CA"]
    assert url.startswith("https://"), "CLOUDAPP_URL должен быть HTTPS"
    context = ssl.create_default_context(cafile=ca)
    with httpx.Client(
        base_url=url,
        verify=context,
        timeout=10,
        trust_env=False,
        follow_redirects=False,
    ) as c:
        yield c


def test_tc001_status(client):
    response = client.get("/status")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_tc002_https(client):
    response = client.get("/status")
    assert response.url.scheme == "https"
    assert response.status_code == 200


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
