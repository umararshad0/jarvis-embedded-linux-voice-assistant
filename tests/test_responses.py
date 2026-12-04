from unittest.mock import patch

import pytest

from responses import respond_to_command


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("hello", "Hello! How can I help you?"),
        ("Hey Jarvis", "Hello! How can I help you?"),
        ("how are you", "I'm doing great. Thanks for asking!"),
        ("who are you", "I am Jarvis, your personal assistant."),
        ("weather", "I cannot check live weather yet."),
        ("help", "You can ask me the time, date, weather, or say hello."),
        ("unknown command", "Sorry, I don't know how to answer that yet."),
    ],
)
def test_command_responses(command, expected):
    with patch("responses.subprocess.run") as mock_run:
        respond_to_command(command)

    mock_run.assert_called_once_with(
        ["spd-say", expected],
        check=False,
        timeout=20,
    )


def test_command_is_case_insensitive():
    with patch("responses.subprocess.run"):
        respond_to_command("HELLO")


def test_command_ignores_surrounding_whitespace():
    with patch("responses.subprocess.run") as mock_run:
        respond_to_command("  hello  ")

    assert mock_run.call_args.args[0][1] == "Hello! How can I help you?"


def test_time_response():
    with patch("responses.subprocess.run") as mock_run:
        respond_to_command("what time is it")

    assert mock_run.call_args.args[0][1].startswith("The time is ")


def test_date_response():
    with patch("responses.subprocess.run") as mock_run:
        respond_to_command("what is today's date")

    assert mock_run.call_args.args[0][1].startswith("Today is ")
