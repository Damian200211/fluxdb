import json
from pathlib import Path

from fluxdb.commands import execute_command
from fluxdb.storage import Storage


class AppendOnlyFile:
    """Manage an append-only log of database operations."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def append(self, command: list[str]) -> None:
        data = json.dumps(command)
        with self._path.open("a", encoding="utf-8") as file:
            file.write(f"{data}\n")

    def replay(self, db: Storage) -> None:
        if not self._path.exists():
            return

        with self._path.open("r", encoding="utf-8") as file:
            for line in file:
                command = json.loads(line)
                execute_command(command, db)
