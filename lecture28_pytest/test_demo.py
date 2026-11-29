import pytest


def is_valid_status(value):
    return value in ("running", "stopped")


def test_running_is_valid():
    result = is_valid_status("running")
    assert result is True


def test_unknown_is_invalid():
    result = is_valid_status("unknown")
    assert result is False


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


@pytest.fixture
def sample_service():
    return {"name": "Test Service", "status": "running"}


def test_sample_status(sample_service):
    assert is_valid_status(sample_service["status"])


def test_fixture_mutates_its_copy(sample_service):
    # Изменяем объект, полученный из fixture (задание 3)
    sample_service["status"] = "stopped"
    assert sample_service["status"] == "stopped"


def test_fixture_is_fresh_in_next_test(sample_service):
    # Fixture с областью function должна вернуть исходное состояние
    assert sample_service["status"] == "running"
