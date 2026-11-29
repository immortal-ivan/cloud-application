"""Учебный файл для раздела 6: демонстрация итоговых состояний pytest.

Здесь намеренно есть проверки, которые должны дать passed, failed,
skipped, xfailed и error. Это не набор тестов Cloud Application.
"""
import pytest


def test_passed():
    assert 1 + 1 == 2


def test_failed():
    assert "running" == "stopped"


@pytest.mark.skip(reason="стенд не подготовлен (учебный пример)")
def test_skipped():
    assert False


@pytest.mark.xfail(reason="известный дефект (учебный пример)", strict=True)
def test_xfailed():
    assert 1 == 2


@pytest.fixture
def broken_resource():
    raise RuntimeError("не удалось подготовить ресурс")


def test_error_in_fixture(broken_resource):
    assert True
