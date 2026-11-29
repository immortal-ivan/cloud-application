"""Модульные тесты (лекция 28): правило статуса, без сети и без БД."""
import pytest


def is_valid_status(value):
    return value in ("running", "stopped")


def test_running_is_valid():
    assert is_valid_status("running") is True


def test_unknown_is_invalid():
    assert is_valid_status("unknown") is False


@pytest.mark.parametrize("value, expected", [
    ("running", True),
    ("stopped", True),
    ("unknown", False),
    ("", False),
    (None, False),
    ("RUNNING", False),
])
def test_status(value, expected):
    assert is_valid_status(value) is expected
