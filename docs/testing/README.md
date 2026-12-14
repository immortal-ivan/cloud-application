# Тестирование Cloud Application: ЛР48–ЛР52

| Работа | Что сделано | Где лежит |
|---|---|---|
| ЛР48 | Автоматизированные проверки API (pytest, httpx), HTTP-вариант на стенде без TLS | tests/test_lr48_api_http.py, отчеты/Отчет_ЛР48.docx |
| ЛР49 | Нагрузочное тестирование GET /status (Locust): P0, P1, P5, P10 | tests/load/locustfile.py, docs/testing/load-results/*.csv, docs/testing/analysis/lr49-protocol.md, отчеты/Отчет_ЛР49.docx |
| ЛР50 | Расчёты и анализ производительности, графики | docs/testing/analysis/lr50-calculations.md, docs/testing/charts/, отчеты/Отчет_ЛР50.docx |
| ЛР51 | Проверки безопасности SEC-01…SEC-06 (SEC-05 BLOCKED: нет TLS) | отчеты/Отчет_ЛР51.docx |
| ЛР52 | Анализ журналов app и db | docs/testing/analysis/lr52-log-analysis.md, отчеты/Отчет_ЛР52.docx |

Файл tests/test_lr48_api.py содержит исходную версию с HTTPS и доверенным CA: она не запускалась, так как стенд работает без TLS.
