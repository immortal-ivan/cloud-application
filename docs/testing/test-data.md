# Наборы тестовых данных (ЛР 46)

Используется операция POST /auth/register. Ограничения из схемы UserRegister: username 3–50 символов; email по шаблону с символом @ и доменной точкой, до 120 символов; password 8–128 символов.

| Набор | Значения | Класс / граница | Ожидаемый результат | Связанный тест |
|---|---|---|---|---|
| D-01 | username=newstudent01, email=newstudent01@example.com, password=Student#2026 | Корректные данные | HTTP 201 | TC-005 |
| D-02 | username=abc (3 символа), email=abc@example.com, password=Student#2026 | Нижняя граница имени | HTTP 201 | дополнительно |
| D-03 | username=ab (2 символа), email=ab@example.com, password=Student#2026 | Ниже нижней границы | HTTP 422 | TC-007 (вариант) |
| D-04 | username = 51 символ, email=long@example.com, password=Student#2026 | Выше верхней границы имени | HTTP 422 | дополнительно |
| D-05 | username=bademail01, email=bad-email, password=Student#2026 | Некорректный формат email | HTTP 422 | TC-007 (вариант) |
| D-06 | username=shortpw01, email=shortpw01@example.com, password=short (5 символов) | Ниже нижней границы пароля | HTTP 422 | TC-007 (вариант) |

Наборы D-02 и D-04 относятся к граничным значениям. Значения 2, 3, 50 и 51 символ используются, потому что ошибки чаще возникают на границах диапазона.
