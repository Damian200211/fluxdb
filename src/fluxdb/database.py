from pathlib import Path

from fluxdb.commands import execute_command, validate_command
from fluxdb.persistence import AppendOnlyFile
from fluxdb.storage import Storage


class Database:
    """Coordinate command execution, storage, and persistence."""

    def __init__(self, path: Path) -> None:
        self._storage = Storage()
        self._aof = AppendOnlyFile(path)
        self._aof.replay(self._storage)

    def execute(self, parts: list[str]) -> str | int | None:
        """Validate, persist, and execute a database command."""
        if not parts:
            return None

        validate_command(parts)
        if parts[0] in ("SET", "DEL"):
            self._aof.append(parts)

        return execute_command(parts, self._storage)
