from pathlib import Path

from fluxdb.commands import parse_command
from fluxdb.database import Database


def main(path: Path = Path("fluxdb.aof")) -> None:
    """Run the interactive FluxDB command-line interface."""
    db = Database(path)

    while True:
        try:
            command = input("fluxdb > ")
            parts = parse_command(command)

            if not parts:
                continue

            if parts[0] == "EXIT":
                break

            result = db.execute(parts)
            if result is None:
                result = "(nil)"
            print(result)

        except ValueError as error:
            print(error)
        except KeyboardInterrupt, EOFError:
            print()
            break
