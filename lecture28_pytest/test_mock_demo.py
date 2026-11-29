from unittest.mock import Mock


def notify_created(send):
    return send("Service created")


def test_notification_call():
    sender = Mock(return_value="accepted")
    assert notify_created(sender) == "accepted"
    sender.assert_called_once_with("Service created")
