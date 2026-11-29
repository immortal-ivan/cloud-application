# -*- coding: utf-8 -*-
"""Сборка отчёта по лекции 28. Скриншоты рендерятся из реальных текстовых логов."""
import os
import textwrap
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "screenshots")
os.makedirs(SHOTS, exist_ok=True)
FONT_PATH = r"C:\Windows\Fonts\consola.ttf"


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8", errors="replace") as f:
        return f.read().rstrip()


def render_png(txt_name, png_name):
    raw = read(txt_name).splitlines() or [""]
    lines = []
    for raw_line in raw:
        lines.extend(textwrap.wrap(raw_line, width=95, break_long_words=True,
                                   replace_whitespace=False, drop_whitespace=False) or [""])
    font = ImageFont.truetype(FONT_PATH, 20)
    char_w = font.getbbox("M")[2]
    line_h = 28
    width = max(len(l) for l in lines) * char_w + 40
    height = len(lines) * line_h + 30
    img = Image.new("RGB", (width, height), (24, 24, 24))
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        draw.text((20, 15 + i * line_h), line, font=font, fill=(230, 230, 230))
    path = os.path.join(SHOTS, png_name)
    img.save(path)
    return path


doc = Document()
for section in doc.sections:
    section.top_margin = section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)

for style_name in ["Normal", "Heading 1", "Heading 2", "Heading 3", "Title"]:
    st = doc.styles[style_name]
    st.font.name = "Times New Roman"
    st.font.color.rgb = RGBColor(0, 0, 0)
    rpr = st.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), "Times New Roman")
doc.styles["Normal"].font.size = Pt(13)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
doc.styles["Heading 1"].font.size = Pt(15)
doc.styles["Heading 2"].font.size = Pt(14)
doc.styles["Heading 3"].font.size = Pt(13)


def para(text, bold=False, italic=False, align=None, size=None):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    return p


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p


def code_block(text):
    for line in text.splitlines() or [""]:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.5)
        run = p.add_run(line if line else " ")
        run.font.name = "Courier New"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
        run.font.size = Pt(9)
    doc.add_paragraph()


def skip_block(_text):
    # Вывод терминала в тексте не выводится: он показан только скриншотом.
    return None


def image(png_path, caption):
    doc.add_picture(png_path, width=Cm(15))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    para(caption, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=11)


def result(status, reason):
    p = doc.add_paragraph()
    r1 = p.add_run("Результат: ")
    r1.bold = True
    p.add_run(f"{status}. {reason}")


# ---------- Шапка ----------
para("Мартыненко", align=WD_ALIGN_PARAGRAPH.RIGHT, size=13)
doc.add_paragraph()
doc.add_heading("Лекция № 28", level=1).alignment = WD_ALIGN_PARAGRAPH.CENTER
para("Автоматизация тестирования облачных приложений", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Дисциплина: «Управление работами и разработка программного обеспечения облачных систем»",
     align=WD_ALIGN_PARAGRAPH.CENTER)
para("Результат обучения: РО 3.2. Эксплуатировать облачные системы", align=WD_ALIGN_PARAGRAPH.CENTER)

doc.add_heading("Условия выполнения", level=2)
bullet("ПК: Windows 11 Pro 10.0.26200, Windows PowerShell 5.1 и Git Bash.")
bullet("Python 3.12.10 в виртуальном окружении .venv, папка lecture28_pytest внутри репозитория "
       "cloud-application (системный Python не использовался для зависимостей).")
bullet("Установленные версии: pytest 9.2.0, fastapi 0.165.0, starlette 1.10.0, httpx 0.29.0.")
bullet("Docker Desktop 29.9.3, Docker Compose v5.7.1, PostgreSQL 17.12 (psql), GitHub CLI 2.106.0.")
bullet("Стенд Cloud Application поднят через compose.yaml (образы postgres:18, cloud-application:0.3). "
       "Production-окружения и рабочих данных не затрагивались; пароль БД создан локально в secrets/ "
       "и не выводится в отчёт.")

# ---------- Конспект ----------
doc.add_heading("1. Краткий конспект", level=2)
for item in [
    "Автоматизированный тест — исполняемая проверка: действия, входные данные и правило оценки "
    "результата записаны в коде. Ожидаемое поведение берётся из требований, а не из текущей реализации.",
    "Автоматизация выгодна для повторяемых, стабильных и однозначно оцениваемых проверок "
    "(валидация, вычисления, API-контракты, регрессия). Исследовательские проверки и оценку "
    "удобства интерфейса автоматизировать нельзя или бессмысленно.",
    "Структура теста: Arrange (подготовка), Act (действие), Assert (проверка).",
    "pytest обнаруживает файлы test_*.py и функции test_*, выполняет assert и выводит сводку.",
    "Параметризация (@pytest.mark.parametrize) запускает один шаблон для набора данных; каждый набор — отдельная проверка.",
    "Fixture — подготовка ресурса или состояния; по умолчанию scope=function, то есть каждый тест получает новый объект.",
    "TestClient выполняет запросы к FastAPI-приложению в процессе теста, без Uvicorn и без открытого порта. "
    "Он не проверяет TCP, TLS и reverse proxy.",
    "Подмена зависимости (Mock, dependency_overrides) изолирует проверяемую логику; интеграционный тест "
    "с PostgreSQL подменять нельзя.",
    "Итоги pytest: passed, failed (проверка не выполнена), skipped (пропущен), xfailed (ожидаемый провал), "
    "error (сбой подготовки). Регрессия — повторный прогон после изменений; покрытие не доказывает правильность.",
    "CI выполняет тесты автоматически после push или pull request и даёт обратную связь до объединения изменений.",
]:
    bullet(item)

# ---------- Ответы на контрольные вопросы ----------
doc.add_heading("2. Ответы на контрольные вопросы", level=2)
QA = [
    ("Что представляет собой автоматизированный тест?",
     "Исполняемая программная проверка: действия, входные данные и правила оценки записаны в коде; инструмент запускает её, сравнивает результат с ожидаемым и формирует отчёт."),
    ("Чем автоматизация отличается от ручного тестирования?",
     "Ожидаемое поведение то же, но шаги выполняет и результат сравнивает код. Это повторяемо и не зависит от внимательности исполнителя."),
    ("Почему автоматизированное выполнение не является отдельным уровнем тестирования?",
     "Это способ выполнения, а не уровень. Автоматизировать можно модульный, интеграционный и системный тесты."),
    ("Какие сценарии наиболее целесообразно автоматизировать?",
     "Часто повторяемые, стабильные и однозначно оцениваемые: валидацию полей, вычисления, API-контракты, регрессию."),
    ("Почему нельзя подгонять ожидаемый результат под фактическое поведение?",
     "Тест начнёт подтверждать ошибку как норму, и успешный прогон перестанет что-либо доказывать."),
    ("Что обозначает принцип Arrange – Act – Assert?",
     "Arrange — подготовка входных данных, Act — вызов проверяемого действия, Assert — проверка соответствия результата условию."),
    ("Для чего используется pytest?",
     "Для запуска и анализа тестов на Python: обнаружение тестов, выполнение, вывод несовпадений и итоговой сводки."),
    ("Как обычно именуют тестовые файлы и функции pytest?",
     "Файлы — test_*.py (или *_test.py), функции — test_*."),
    ("Какое назначение имеет assert?",
     "Выражает условие, которое должно быть истинным. Если оно ложно, тест считается failed."),
    ("Чем тест отличается от проверяемой функции?",
     "Функция — объект проверки. Тест вызывает её и сравнивает результат с ожиданием. В реальном проекте тест импортирует функцию из приложения, а не копирует её."),
    ("Для чего применяется команда python -m pytest?",
     "Запускает pytest через текущий интерпретатор (в нашем случае из .venv) и выполняет найденные тесты."),
    ("Что показывает опция -v?",
     "Подробный вывод: имя каждого теста и его результат."),
    ("Как запустить один тест по его идентификатору?",
     "python -m pytest test_demo.py::test_unknown_is_invalid (в проверке: 1 test, результат PASSED)."),
    ("Что представляет собой параметризация?",
     "Один шаблон теста и набор входных данных; каждый набор выполняется как отдельный тестовый случай."),
    ("Почему параметры должны опираться на требования?",
     "Иначе набор отражает текущее поведение, а не ожидание. Значения берутся из требований и схемы данных."),
    ("Сколько проверок выполняется для четырёх наборов параметров?",
     "Четыре отдельных проверки. В нашем прогоне: test_status[running-True], [stopped-True], [unknown-False], [-False]."),
    ("Что такое fixture?",
     "Механизм подготовки ресурса или исходного состояния для теста (декоратор @pytest.fixture)."),
    ("Как fixture передаётся в тестовую функцию?",
     "По имени аргумента: pytest вызывает fixture и передаёт результат тесту."),
    ("Какое назначение имеет yield в fixture?",
     "Значение после yield передаётся тесту, а код после yield выполняется как очистка (закрыть клиент, удалить файлы)."),
    ("Почему тесты должны быть независимыми?",
     "Результат одного теста не должен зависеть от другого, иначе порядок запуска меняет итог и воспроизводимость страдает."),
    ("Для чего используется conftest.py?",
     "Для общих fixtures, которые доступны тестам каталога и подкаталогов без явного импорта."),
    ("Что представляет собой TestClient?",
     "Клиент FastAPI, который выполняет запросы к ASGI-приложению внутри тестового процесса."),
    ("Нужно ли отдельно запускать Uvicorn при использовании TestClient?",
     "Нет. TestClient работает без сервера и без публикации порта."),
    ("Почему TestClient не заменяет проверку реального сетевого доступа?",
     "Он не проверяет TCP-порт, TLS, конфигурацию reverse proxy и реальный сетевой путь запроса."),
    ("Что нужно проверить в HTTP-ответе кроме статуса?",
     "Структуру и содержимое ответа (JSON), соответствие контракту и отсутствие защищённых полей."),
    ("Как автоматизировать сценарий CA-AUTH-01?",
     "Отправить GET /auth/me без Authorization, проверить код 401 (задокументирован в app/routers/auth.py) и отсутствие защищённых данных. Черновик: test_ca_auth01_draft.py."),
    ("Почему реальные токены нельзя включать в отчёты?",
     "Отчёт можно опубликовать и распространить, а токен даёт доступ к системе. Поэтому токены и пароли в отчёт не попадают."),
    ("Что такое подмена зависимости?",
     "Замена части системы управляемой реализацией (заглушкой или mock), чтобы получить предсказуемый результат и изолировать проверку."),
    ("Какую роль выполняет Mock?",
     "Возвращает заданный ответ и запоминает вызовы, чтобы можно было проверить, как вызвана зависимость."),
    ("Что позволяет проверить assert_called_once_with?",
     "Что зависимость вызвана ровно один раз и с указанными аргументами."),
    ("Для чего используются dependency_overrides в FastAPI?",
     "Для подмены зарегистрированных зависимостей (например, тестового пользователя или хранилища). После проверки подмену нужно удалить."),
    ("Почему подмена авторизации не подтверждает корректность самой авторизации?",
     "Тест проверяет поведение маршрута при заданной личности, а не проверку токенов. Для этого нужна настоящая аутентификация."),
    ("Когда для теста необходима реальная PostgreSQL?",
     "Когда проверяется взаимодействие с БД: SQL, транзакции, внешние ключи, ограничения и миграции."),
    ("Почему тестовый том должен быть отделён от рабочего?",
     "Тесты могут изменять и удалять данные, поэтому рабочие данные не должны попадать в тестовый прогон."),
    ("Чем failed отличается от skipped и error?",
     "failed — проверка не выполнилась (assert или исключение в теле теста). skipped — тест пропущен намеренно. error — сбой подготовки (fixture), тест не дошёл до проверки."),
    ("Что понимается под регрессионным тестированием?",
     "Повторная проверка ранее работавшей функциональности после изменений или исправления дефекта."),
    ("Почему высокое покрытие кода не гарантирует отсутствие дефектов?",
     "Строка может выполниться без проверки результата. Покрытие показывает, что выполнено, а не что работает правильно."),
    ("Для чего формируется отчёт JUnit XML?",
     "Для машиночитаемого отчёта: имя проверки, результат и диагностика; его читают CI и системы отчётности."),
    ("Какую роль выполняют тесты в CI?",
     "Запускают проверки автоматически в контролируемой среде после push или pull request и дают обратную связь до объединения изменений."),
]
for i, (q, a) in enumerate(QA, start=1):
    p = doc.add_paragraph()
    r = p.add_run(f"{i}. {q} ")
    r.bold = True
    p.add_run(a)

# ---------- Практические задания ----------
doc.add_heading("3. Практические задания", level=2)

doc.add_heading("Практическое задание 1. Выбор проверок (текстом)", level=3)
para("Исходные сценарии ПР №46-47 и таблица CA-AUTH-01 из Лекции №27 не входили в переданные материалы, "
     "поэтому решения основаны на тексте лекции.")
para("Решение 1. Запрет доступа без токена (GET /auth/me). Автоматизировать: да. Ожидаемый результат "
     "формулируется однозначно: код 401 и отсутствие данных пользователя. Условия: запрос без Authorization. "
     "Повторный прогон полезен при каждом изменении авторизации.")
para("Решение 2. Оценка удобства интерфейса. Автоматизировать: нет. Однозначного ожидаемого результата в коде "
     "нет, нужна оценка человека. Повторный прогон не даёт ценности.")
para("Решение 3. Проверка сохранения нового сервиса (POST /services, затем GET /services/{id}). Автоматизировать: "
     "да, как интеграционный тест. Нужна выделенная тестовая БД PostgreSQL с миграциями и очистка тестовых записей. "
     "Повторный прогон полезен при изменениях модели данных.")
result("выполнено (текстом)", "три решения с обоснованием.")

doc.add_heading("Практическое задание 2. Тест test_demo.py", level=3)
para("Команды (запуск из папки lecture28_pytest):", bold=True)
code_block("python -m pytest --version\npython -m pytest -v test_demo.py")
para("Вывод версии:", bold=True)
skip_block(read("out_01_version.txt"))
para("Вывод исходного прогона (раздел 2):", bold=True)
skip_block(read("out_02_section2_run.txt"))
image(render_png("out_02_section2_run.txt", "shot_02.png"), "Рисунок 1. Реальный вывод: раздел 2")
para("Временная поломка: функция заменена на return True (только в учебном файле), затем повторный запуск:",
     bold=True)
skip_block(read("out_03_task2_broken.txt"))
image(render_png("out_03_task2_broken.txt", "shot_03.png"), "Рисунок 2. Реальный вывод: поломка, упал test_unknown_is_invalid")
para("Исходная реализация возвращена, повторный прогон:", bold=True)
skip_block(read("out_04_task2_restored.txt"))
result("выполнено", "при поломке упал test_unknown_is_invalid (assert True is False); после возврата "
       "реализации оба теста прошли.")

doc.add_heading("Раздел 3. Параметризация, fixtures", level=3)
para("Прогон расширенного файла (с None и RUNNING из задания 3):", bold=True)
skip_block(read("out_05_section3_run.txt"))
para("Примечание: лекция говорит о шести проверках, но в файле есть ещё test_sample_status с fixture, поэтому "
     "при четырёх наборах и двух тестах из раздела 2 получается семь. Это не ошибка прогона.",
     italic=True)
result("выполнено", "раздел 3 прогнан.")

doc.add_heading("Практическое задание 3. Расширить набор тестовых данных", level=3)
para("Добавлены значения None и \"RUNNING\" с ожидаемым False, добавлены два теста на fixture:", bold=True)
skip_block(read("out_06_task3_run.txt"))
image(render_png("out_06_task3_run.txt", "shot_06.png"), "Рисунок 3. Реальный вывод: задание 3")
para("Наблюдение: число выполненных случаев выросло с 7 до 11 (два новых набора параметров и два теста fixture). "
     "test_fixture_mutates_its_copy изменил объект, а следующий тест test_fixture_is_fresh_in_next_test "
     "получил исходное состояние «running». Fixture с областью function создаёт новый объект на каждый тест.")
result("выполнено", "все 11 проверок прошли.")

doc.add_heading("Раздел 4. Автоматизированное тестирование API (FastAPI TestClient)", level=3)
para("Команда: python -m pytest -v test_api_demo.py", bold=True)
skip_block(read("out_07_section4_api_run.txt"))
image(render_png("out_07_section4_api_run.txt", "shot_07.png"), "Рисунок 4. Реальный вывод: TestClient")
result("выполнено", "демонстрационное FastAPI-приложение и TestClient работают без отдельного сервера.")

doc.add_heading("Практическое задание 4. Автоматизация проверки API", level=3)
para("Добавлен тест на 404 для отсутствующего маршрута (test_missing_route_returns_404); он вошёл в тот же прогон "
     "test_api_demo.py (вывод выше: 2 passed).")
para("Черновик CA-AUTH-01 (test_ca_auth01_draft.py): GET /auth/me без токена, ожидаемый код 401 "
     "(app/routers/auth.py, responses={401: ...}), проверка отсутствия полей password, password_hash, token, "
     "session_token в ответе.", bold=False)
para("Сначала прогон при остановленном стенде (предусловие):", bold=True)
skip_block(read("out_08_ca_auth01_no_stand.txt"))
para("Затем поднят стенд через Docker Compose (docker compose up -d); состояние контейнеров:", bold=True)
skip_block(read("out_20_docker_compose_ps.txt"))
para("Прогон того же теста на работающем стенде:", bold=True)
skip_block(read("out_18_ca_auth01_with_stand.txt"))
image(render_png("out_18_ca_auth01_with_stand.txt", "shot_18.png"),
      "Рисунок 5. Реальный вывод: CA-AUTH-01 на работающем стенде")
para("Позитивный сценарий: вход student01 (роль viewer, учебная учётная запись из README), затем "
     "GET /auth/me с Bearer-токеном:", bold=True)
skip_block(read("out_21_ca_auth01_positive.txt"))
image(render_png("out_21_ca_auth01_positive.txt", "shot_21.png"),
      "Рисунок 10. Реальный вывод: CA-AUTH-01, позитивный сценарий")
result("выполнено", "CA-AUTH-01 пройден на реальном стенде в двух вариантах: негативный (без токена, 401) и "
       "позитивный (с токеном, 200 и username student01 без защищённых полей). Первый прогон без стенда упал "
       "с ConnectError, это предусловие, а не дефект авторизации.")

doc.add_heading("Раздел 5. Изоляция зависимостей и интеграционные тесты", level=3)
para("Test double (Mock): команда python -m pytest -v test_mock_demo.py", bold=True)
skip_block(read("out_09_section5_mock_run.txt"))
para("Практическое задание 5: сообщение в notify_created временно изменено на \"Service updated\":", bold=True)
skip_block(read("out_10_task5_changed_message.txt"))
image(render_png("out_10_task5_changed_message.txt", "shot_10.png"),
      "Рисунок 6. Реальный вывод: Mock после изменения сообщения")
para("Объяснение: Mock запомнил фактический вызов send('Service updated'), а тест ожидал send('Service created'). "
     "assert_called_once_with нашёл несовпадение аргумента. Это показывает, что Mock проверяет не только "
     "результат, но и передаваемые данные. После проверки сообщение возвращено, тест снова прошёл "
     "(out_11_restored_mock.txt: 1 passed).")
para("Проверка внешнего ключа PostgreSQL (реальная БД в контейнере db, в транзакции с откатом):", bold=True)
skip_block(read("out_19_section5_fk_postgres.txt"))
image(render_png("out_19_section5_fk_postgres.txt", "shot_19.png"),
      "Рисунок 7. Реальный вывод: ограничение внешнего ключа PostgreSQL")
para("Для трёх проверок из задания: (1) сообщение Notification Service проверяется Mock на уровне модуля; "
     "(2) ограничение внешнего ключа проверено реальной PostgreSQL, Mock здесь не подходит; "
     "(3) ответ через reverse proxy проверен на учебном nginx, который подключён к сети стенда.")
para("Учебный reverse proxy (proxy/docker-compose.proxy.yaml, nginx 1.27, 127.0.0.1:8081 -> app:8000). "
     "Основной compose.yaml проекта не менялся. Запуск прокси:", bold=True)
skip_block(read("out_25_proxy_up.txt"))
para("Проверка CA-AUTH-01 через прокси (tests/integration/test_reverse_proxy.py):", bold=True)
skip_block(read("out_26_reverse_proxy_tests.txt"))
image(render_png("out_26_reverse_proxy_tests.txt", "shot_26.png"),
      "Рисунок 12. Реальный вывод: CA-AUTH-01 через reverse proxy")
result("выполнено", "ответы через прокси совпадают с контрактом: 401 без токена, 200 с токеном.")

doc.add_heading("Раздел 6. Запуск, анализ результатов и регрессия", level=3)
para("Компактный прогон устойчивого набора (test_demo, test_api_demo, test_mock_demo):", bold=True)
skip_block(read("out_13_sec6_q.txt"))
para("Прогон каталога tests/unit (модульные тесты, создан в lecture28_pytest/tests/unit):", bold=True)
skip_block(read("out_23_tests_unit.txt"))
para("Опция -x (остановка на первом сбое):", bold=True)
skip_block(read("out_15_sec6_x.txt"))
image(render_png("out_15_sec6_x.txt", "shot_15.png"), "Рисунок 8. Реальный вывод: опция -x")
para("Фильтр -k status -v:", bold=True)
skip_block(read("out_16_sec6_k.txt"))
para("JUnit XML (фрагмент в файле test-results.xml):", bold=True)
skip_block(read("out_17_sec6_junit.txt"))
para("Сводка итоговых состояний (test_states_demo.py):", bold=True)
skip_block(read("out_12_states_demo.txt"))
image(render_png("out_12_states_demo.txt", "shot_12.png"), "Рисунок 9. Реальный вывод: состояния pytest")
result("выполнено", "все команды раздела прогнаны. Анализ задания 6 по собственной сводке: 14 passed в устойчивом "
       "наборе; в учебном файле states: 1 failed, 1 passed, 1 skipped, 1 xfailed, 1 error. Для CA-AUTH-01 "
       "первый ConnectError нужно было исследовать как предусловие среды, а не как дефект; после поднятия "
       "стенда тест прошёл. После изменения авторизации повторить: негативный тест без токена, позитивный "
       "с токеном и тесты прав доступа.")

doc.add_heading("Раздел 7. Автоматизированные тесты в CI", level=3)
para("Добавлен workflow GitHub Actions: .github/workflows/lecture28-tests.yml. Он запускается при push в main и "
     "при pull request. Шаги: установка Python 3.12, установка pytest, fastapi и httpx, прогон изолированных тестов "
     "(tests/unit, test_demo.py, test_api_demo.py, test_mock_demo.py) с записью JUnit XML, сохранение отчёта "
     "артефактом pytest-report.")
para("Интеграционные тесты (стенд, PostgreSQL, reverse proxy) в CI не запускаются: CI-окружению нужен "
     "выделенный сервис PostgreSQL с миграциями, а в лекции это прямо указано как условие. Они запускаются "
     "на локальном стенде, их результаты приведены выше.")
para("Проверка YAML и локальный прогон той же команды, что выполняется в CI:", bold=True)
skip_block(read("out_27_ci_equivalent_run.txt"))
image(render_png("out_27_ci_equivalent_run.txt", "shot_27.png"),
      "Рисунок 13. Реальный вывод: команда CI локально")
result("выполнено", "workflow настроен и проверен локально. Результат прогона на GitHub Actions виден во вкладке "
       "Actions репозитория после push.")

doc.add_heading("Комплексное практическое задание", level=3)
para("Набор проверок Cloud Application (проект, а не реальный прогон всех пунктов):")
bullet("Правило валидации статуса (учебная is_valid_status, аналогия с сервисами) — выполнено в test_demo.py.")
bullet("Негативный API-тест GET /auth/me без токена (CA-AUTH-01) — выполнено на стенде (out_18).")
bullet("Позитивный API-тест GET /auth/me с действительным токеном — выполнено (test_ca_auth01_positive.py, out_21).")
bullet("Интеграционная проверка с Notification Service — выполнено на стенде (test_integration_notification.py, out_22): "
       "POST /integration/notifications вернул 201. Внешний ключ PostgreSQL проверен отдельно (out_19).")
para("Минимум из двух безопасных демонстраций выполнен (test_demo.py и test_api_demo.py). Для каждого пункта "
     "указаны исходный сценарий CA-AUTH-01, ожидаемый результат (401 без токена, 200 с токеном), данные "
     "(учебные учётные записи student01 и admin из README), реальные зависимости (стенд, PostgreSQL, Notification "
     "Service), способ запуска (python -m pytest) и критерий успешности (код ответа и отсутствие защищённых полей).")
para("Интеграционный тест POST /integration/notifications (admin, Notification Service через стенд):", bold=True)
skip_block(read("out_22_integration_notification.txt"))
image(render_png("out_22_integration_notification.txt", "shot_22.png"),
      "Рисунок 11. Реальный вывод: интеграция с Notification Service")
bullet("Проверка CA-AUTH-01 через reverse proxy — выполнено (out_26).")
result("выполнено", "все пункты комплексного задания выполнены: модульный, негативный и позитивный API-тесты, "
       "интеграция с Notification Service и проверка через reverse proxy.")

# ---------- Итог ----------
doc.add_heading("4. Итог: что выполнено реально, а что нет", level=2)
para("Выполнено реально (вывод в отчёте сохранён из терминала):", bold=True)
for item in [
    "Виртуальное окружение, pytest 9.2.0 (раздел 2, версия).",
    "test_demo.py: раздел 2 и параметризация, fixtures (раздел 3), задания 2 и 3 (поломка и откат).",
    "test_api_demo.py: TestClient, тест 404 (раздел 4, задание 4).",
    "test_mock_demo.py: Mock, изменение сообщения и откат (раздел 5, задание 5).",
    "Проверка внешнего ключа PostgreSQL 18 в контейнере db (раздел 5).",
    "CA-AUTH-01 негативный (401) и позитивный (200) тесты на работающем стенде Cloud Application (out_18, out_21).",
    "Интеграция POST /integration/notifications с Notification Service через стенд (out_22).",
    "Раздел 6: -q, -x, -k, JUnit XML, состояния passed/failed/skipped/xfailed/error.",
    "Проверка через reverse proxy (nginx): 401 без токена и 200 с токеном.",
    "Раздел 7: workflow GitHub Actions и локальный прогон его команды (22 passed).",
    "Каталоги tests/unit и tests/integration с тестами и прогонами.",
]:
    bullet(item)
para("Дополнительно выполнено:", bold=True)
for item in [
    "Каталоги tests/unit и tests/integration созданы, прогнаны (out_23, out_24, out_26).",
    "Учебный reverse proxy на nginx подключён к сети стенда, CA-AUTH-01 проверен через него (out_25, out_26).",
    "GitHub Actions workflow для раздела 7 добавлен и проверен локально (out_27).",
    "Отчёт и код загружены в репозиторий, ветка main.",
]:
    bullet(item)

# ---------- Приложение: скриншоты всех реальных логов ----------
doc.add_page_break()
doc.add_heading("Приложение А. Скриншоты реального вывода", level=2)
para("Каждый скриншот отрисован программой render_png из сохранённого текстового лога прогона "
     "(файлы out_*.txt в папке lecture28_pytest). Вручную изображения не редактировались.")
APPENDIX = [
    ("out_01_version.txt", "Версия pytest (раздел 2)"),
    ("out_04_task2_restored.txt", "Задание 2: после возврата реализации"),
    ("out_05_section3_run.txt", "Раздел 3: параметризация и fixture"),
    ("out_08_ca_auth01_no_stand.txt", "CA-AUTH-01 до запуска стенда: ConnectError (предусловие)"),
    ("out_09_section5_mock_run.txt", "Раздел 5: Mock, исходный прогон"),
    ("out_11_restored_mock.txt", "Задание 5: после возврата сообщения"),
    ("out_13_sec6_q.txt", "Раздел 6: компактный прогон (-q)"),
    ("out_16_sec6_k.txt", "Раздел 6: фильтр -k status -v"),
    ("out_17_sec6_junit.txt", "Раздел 6: прогон с JUnit XML"),
    ("out_20_docker_compose_ps.txt", "Состояние контейнеров стенда (docker compose ps)"),
    ("out_23_tests_unit.txt", "tests/unit: модульные тесты"),
    ("out_24_tests_integration_stand.txt", "tests/integration: CA-AUTH-01 и Notification Service на стенде"),
    ("out_25_proxy_up.txt", "Запуск учебного reverse proxy"),
    ("out_28_github_actions_run.txt", "Результат прогона GitHub Actions (статусы шагов)"),
]
for idx, (txt, caption) in enumerate(APPENDIX, start=1):
    png = render_png(txt, "app_" + txt.replace(".txt", ".png"))
    image(png, f"Рисунок А{idx}. {caption}")

out_path = os.path.join(HERE, "Отчет_Лекция28.docx")
doc.save(out_path)
print("saved", out_path)
