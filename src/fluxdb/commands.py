from fluxdb.storage import Storage


def parse_command(command: str) -> list[str]:
    """Split a command into components and normalize the command name."""
    parts = command.split(maxsplit=2)
    if parts:
        parts[0] = parts[0].upper()
    return parts


def validate_command(parts: list[str]) -> None:
    """Validate the command structure."""

    if not parts:
        return

    command = parts[0]

    if command == "SET":
        if len(parts) != 3:
            raise ValueError("Error: SET command requires a key and a value.")

    elif command in ("GET", "DEL"):
        if len(parts) != 2:
            raise ValueError(f"Error: {command} command requires a key.")

    else:
        raise ValueError(f"Error: Unknown command '{command}'.")


def execute_command(parts: list[str], db: Storage) -> str | int | None:
    """Execute a command on the given Storage instance."""
    validate_command(parts)
    if not parts:
        return None

    command = parts[0]

    if command == "SET":
        key, value = parts[1], parts[2]
        db.set(key, value)
        return "OK"

    elif command == "GET":
        return db.get(parts[1])

    elif command == "DEL":
        return db.delete(parts[1])
    else:
        raise AssertionError(f"Unhandled command: {command}")
