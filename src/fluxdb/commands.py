from fluxdb.storage import Storage


def parse_command(command: str) -> list[str]:
    """Split a command into components and normalize the command name."""
    parts = command.split(maxsplit=2)
    if parts:
        parts[0] = parts[0].upper()
    return parts


def execute_command(parts: list[str], db: Storage) -> str | int | None:
    """Execute a command on the given Storage instance."""
    if not parts:
        return None

    command = parts[0]

    if command == "SET":
        if len(parts) != 3:
            raise ValueError("Error: SET command requires a key and a value.")
        key, value = parts[1], parts[2]
        db.set(key, value)
        return "OK"

    elif command == "GET":
        if len(parts) != 2:
            raise ValueError("Error: GET command requires a key.")
        return db.get(parts[1])

    elif command == "DEL":
        if len(parts) != 2:
            raise ValueError("Error: DEL command requires a key.")
        return db.delete(parts[1])

    else:
        raise ValueError(f"Error: Unknown command '{command}'.")
