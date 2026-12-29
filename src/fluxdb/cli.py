from fluxdb.commands import execute_command, parse_command
from fluxdb.storage import Storage


def main() -> None:
    """Run the interactive FluxDB command-line interface."""
    db = Storage()

    while True:
        try:
            command = input("fluxdb > ")
            parts = parse_command(command)

            if not parts:
                continue

            if parts[0] == "EXIT":
                break

            result = execute_command(parts, db)
            if result is None:
                result = "(nil)"
            print(result)

        except ValueError as error:
            print(error)
        except KeyboardInterrupt, EOFError:
            print()
            break
