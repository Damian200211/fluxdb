def parse_command(command: str) -> list[str]:
    """Split a command into components and normalize the command name."""
    parts = command.split(maxsplit=2)
    if parts:
        parts[0] = parts[0].upper()
    return parts
