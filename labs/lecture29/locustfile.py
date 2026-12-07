from locust import HttpUser, task, between


class StatusUser(HttpUser):
    """Сценарий 1: одиночная проверка доступности GET /status (из лекции 29)."""
    wait_time = between(1, 2)

    @task
    def check_status(self):
        with self.client.get("/status", timeout=5, catch_response=True) as response:
            if response.status_code != 200:
                response.failure("Unexpected status")


class ServicesReadUser(HttpUser):
    """Сценарий 2: чтение каталога сервисов тестовым пользователем с ролью viewer.
    Вход выполняется один раз при старте виртуального пользователя."""
    wait_time = between(1, 2)
    token = None

    def on_start(self):
        with self.client.post("/auth/login", json={"username": "loadtest01", "password": "LoadTest#2026"},
                              timeout=5, catch_response=True, name="/auth/login") as r:
            if r.status_code == 200:
                self.token = r.json()["access_token"]
                r.success()
            else:
                r.failure(f"login {r.status_code}")

    @task
    def list_services(self):
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        with self.client.get("/services", headers=headers, timeout=5, catch_response=True, name="/services") as r:
            if r.status_code != 200:
                r.failure(f"Unexpected status {r.status_code}")
