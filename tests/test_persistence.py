import json
from pathlib import Path

import pytest

from fluxdb.persistence import AppendOnlyFile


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
