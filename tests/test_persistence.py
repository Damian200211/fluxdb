import json
from pathlib import Path

import pytest

from fluxdb.persistence import AppendOnlyFile
from fluxdb.storage import Storage


def test_append_creates_file(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    aof.append(["SET", "name", "Damian"])

    assert path.exists()
    assert path.read_text(encoding="utf-8") == '["SET", "name", "Damian"]\n'


def test_append_preserves_previous_commands(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    aof.append(["SET", "name", "Damian"])
    aof.append(["SET", "age", "24"])

    assert path.read_text(encoding="utf-8") == (
        '["SET", "name", "Damian"]\n["SET", "age", "24"]\n'
    )


@pytest.mark.parametrize(
    "value",
    ["Hello World", 'Hello "Damian"', "Hello\nWorld", "こんにちは", ""],
)
def test_append_special_values(tmp_path: Path, value: str) -> None:
    path = tmp_path / "test.aof"
    command = ["SET", "message", value]

    aof = AppendOnlyFile(path)
    aof.append(command)
    contents = path.read_text(encoding="utf-8")

    assert len(contents.splitlines()) == 1
    assert contents.endswith("\n")
    restored = json.loads(contents)
    assert restored == command


def test_replay_restores_data(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    aof.append(["SET", "name", "Damian"])
    aof.append(["SET", "age", "24"])

    storage = Storage()
    aof.replay(storage)

    assert storage.get("name") == "Damian"
    assert storage.get("age") == "24"


def test_replay_preserves_operation_order(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    aof.append(["SET", "name", "Damian"])
    aof.append(["SET", "name", "John"])
    aof.append(["SET", "age", "24"])
    aof.append(["DEL", "age"])

    storage = Storage()
    aof.replay(storage)

    assert storage.get("name") == "John"
    assert storage.get("age") is None


def test_replay_missing_file(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    storage = Storage()
    aof.replay(storage)

    assert not path.exists()
    assert storage.get("name") is None


def test_replay_empty_file(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"
    path.touch()

    aof = AppendOnlyFile(path)
    storage = Storage()
    aof.replay(storage)

    assert storage.get("name") is None
    assert path.read_text(encoding="utf-8") == ""


@pytest.mark.parametrize(
    "value",
    [
        "Hello World",
        'Hello "Damian"',
        "Hello\nWorld",
        "こんにちは",
        "",
    ],
)
def test_replay_special_values(tmp_path: Path, value: str) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    aof.append(["SET", "message", value])

    storage = Storage()
    aof.replay(storage)

    assert storage.get("message") == value


def test_replay_does_not_modify_log(tmp_path: Path) -> None:
    path = tmp_path / "test.aof"

    aof = AppendOnlyFile(path)
    aof.append(["SET", "name", "Damian"])
    aof.append(["SET", "age", "24"])
    original_contents = path.read_bytes()

    storage = Storage()
    aof.replay(storage)

    assert storage.get("name") == "Damian"
    assert storage.get("age") == "24"
    assert path.read_bytes() == original_contents
