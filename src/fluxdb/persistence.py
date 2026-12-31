import json
from pathlib import Path


class AppendOnlyFile:
    """Manage an append-only log of database operations."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def append(self, command: list[str]) -> None:
        data = json.dumps(command)
        with self._path.open("a", encoding="utf-8") as file:
            file.write(f"{data}\n")

    def replay(self) -> None:
        pass
