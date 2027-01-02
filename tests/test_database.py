from pathlib import Path

import pytest

from fluxdb.database import Database
from fluxdb.persistence import AppendOnlyFile


def test_database_persists_across_restarts(tmp_path: Path) -> None:
    path = tmp_path / "db.aof"
    db = Database(path)
    assert db.execute(["SET", "name", "Damian"]) == "OK"

    restarted_db = Database(path)

    assert restarted_db.execute(["GET", "name"]) == "Damian"


def test_get_does_not_modify_log(tmp_path: Path) -> None:
    path = tmp_path / "db.aof"
    db = Database(path)

    db.execute(["SET", "name", "Damian"])
    original_contents = path.read_bytes()

    assert db.execute(["GET", "name"]) == "Damian"
    assert db.execute(["GET", "missing"]) is None

    assert path.read_bytes() == original_contents


@pytest.mark.parametrize(
    "command",
    [
        ["SET"],
        ["SET", "name"],
        ["DEL"],
        ["UNKNOWN"],
    ],
)
def test_invalid_commands_are_not_persisted(tmp_path: Path, command: list[str]) -> None:
    path = tmp_path / "db.aof"
    db = Database(path)

    db.execute(["SET", "name", "Damian"])
    original_contents = path.read_bytes()

    with pytest.raises(ValueError):
        db.execute(command)

    assert path.read_bytes() == original_contents
    assert db.execute(["GET", "name"]) == "Damian"


def test_deleted_keys_remain_deleted_after_restart(tmp_path: Path) -> None:
    path = tmp_path / "db.aof"
    db = Database(path)

    db.execute(["SET", "name", "Damian"])
    db.execute(["SET", "age", "30"])
    assert db.execute(["DEL", "name"]) == 1

    restarted_db = Database(path)
    assert restarted_db.execute(["GET", "name"]) is None
    assert restarted_db.execute(["GET", "age"]) == "30"


def test_empty_command_is_ignored(tmp_path: Path) -> None:
    path = tmp_path / "db.aof"
    db = Database(path)

    assert db.execute([]) is None
    assert not path.exists()


def test_failed_append_does_not_modify_storage(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    path = tmp_path / "db.aof"
    db = Database(path)

    db.execute(["SET", "name", "Damian"])

    def failing_append(self: AppendOnlyFile, command: list[str]) -> None:
        raise OSError("Disk full")

    monkeypatch.setattr(AppendOnlyFile, "append", failing_append)

    with pytest.raises(OSError, match="Disk full"):
        db.execute(["SET", "name", "John"])

    assert db.execute(["GET", "name"]) == "Damian"
