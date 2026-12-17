import pytest

from fluxdb.commands import parse_command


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
