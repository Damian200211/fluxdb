import pytest

from fluxdb.commands import execute_command, parse_command
from fluxdb.storage import Storage


@pytest.mark.parametrize(
    "command, expected",
    [
        ("set name Damian", ["SET", "name", "Damian"]),
        ("GET name", ["GET", "name"]),
        ("DEL name", ["DEL", "name"]),
        ("get name", ["GET", "name"]),
        ("sEt Name Damian", ["SET", "Name", "Damian"]),
        ("", []),
        ("   ", []),
        ("SET", ["SET"]),
        ("SET msg Hello World", ["SET", "msg", "Hello World"]),
        ("   GET name   ", ["GET", "name"]),
        ("SET msg Hello  World", ["SET", "msg", "Hello  World"]),
        ("set  name  Damian", ["SET", "name", "Damian"]),
    ],
)
def test_parse_command(command: str, expected: list[str]) -> None:
    assert parse_command(command) == expected


def test_execute_set() -> None:
    db = Storage()
    result = execute_command(["SET", "name", "Damian"], db)
    assert result == "OK"
    assert db.get("name") == "Damian"


def test_execute_get() -> None:
    db = Storage()
    db.set("name", "Damian")
    result = execute_command(["GET", "name"], db)
    assert result == "Damian"


def test_execute_get_missing() -> None:
    db = Storage()
    result = execute_command(["GET", "missing_key"], db)
    assert result is None


def test_execute_del() -> None:
    db = Storage()
    db.set("name", "Damian")
    result = execute_command(["DEL", "name"], db)
    assert result == 1
    assert db.get("name") is None


def test_execute_del_missing() -> None:
    db = Storage()
    result = execute_command(["DEL", "missing_key"], db)
    assert result == 0


def test_execute_empty_command() -> None:
    db = Storage()
    result = execute_command([], db)
    assert result is None


def test_execute_sequential_commands() -> None:
    db = Storage()
    assert execute_command(parse_command("SET name Damian"), db) == "OK"
    assert execute_command(parse_command("GET name"), db) == "Damian"
    assert execute_command(parse_command("SET name John"), db) == "OK"
    assert execute_command(parse_command("GET name"), db) == "John"
    assert execute_command(parse_command("DEL name"), db) == 1
    assert execute_command(parse_command("GET name"), db) is None


@pytest.mark.parametrize(
    "command, expected_message",
    [
        (["SET"], "Error: SET command requires a key and a value."),
        (["SET", "name"], "Error: SET command requires a key and a value."),
        (["GET"], "Error: GET command requires a key."),
        (["DEL"], "Error: DEL command requires a key."),
        (["UNKNOWN"], "Error: Unknown command 'UNKNOWN'."),
        (
            ["SET", "name", "value", "extra"],
            "Error: SET command requires a key and a value.",
        ),
        (["GET", "name", "extra"], "Error: GET command requires a key."),
        (["DEL", "name", "extra"], "Error: DEL command requires a key."),
    ],
)
def test_execute_command_errors(command: list[str], expected_message: str) -> None:
    db = Storage()
    with pytest.raises(ValueError) as exc_info:
        execute_command(command, db)
    assert str(exc_info.value) == expected_message
