from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/status")
def status():
    return {"status": "ok"}


def test_status_api():
    with TestClient(app) as client:
        response = client.get("/status")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_route_returns_404():
    # Задание 4: отсутствующий маршрут должен давать 404
    with TestClient(app) as client:
        response = client.get("/not-found")
    assert response.status_code == 404
