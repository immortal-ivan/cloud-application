"""ЛР49: нагрузочный сценарий GET /status для Locust.

Переменные окружения: CLOUDAPP_CA (путь к доверенному CA-файлу).
Адрес передаётся через --host. Сценарий только читает данные.
"""
import os

from locust import HttpUser, between, task


class CloudUser(HttpUser):
    wait_time = between(1, 2)

    def on_start(self):
        # Для HTTPS задайте CLOUDAPP_CA (доверенный CA; проверка TLS не отключается).
        # Для HTTP-стенда переменная не нужна.
        ca = os.environ.get("CLOUDAPP_CA")
        if ca:
            self.client.verify = ca

    @task
    def check_status(self):
        with self.client.get(
            "/status",
            timeout=5,
            allow_redirects=False,
            catch_response=True,
            name="/status",
        ) as response:
            if response.status_code != 200:
                response.failure(f"HTTP {response.status_code}")
                return
            try:
                data = response.json()
            except ValueError:
                response.failure("Invalid JSON")
                return
            if not isinstance(data, dict) or data.get("status") != "ok":
                response.failure("Unexpected response body")
