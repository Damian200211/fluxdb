# FluxDB

[![FluxDB CI](https://github.com/Damian200211/fluxdb/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Damian200211/fluxdb/actions/workflows/ci.yml)

FluxDB is a Redis-inspired, in-memory key-value database built from scratch in Python. You can store, retrieve, and delete strings from an interactive terminal or through the Python API.

I built FluxDB to learn how databases work under the hood. The first version separates command parsing, execution, and storage so I can test each part independently. The next step is recovering data after a restart.

**Data lasts for one session.** Closing FluxDB clears all keys. Each session starts with an empty database.

## Quick start

Use Python 3.15 or later and [uv](https://docs.astral.sh/uv/). FluxDB has no third-party runtime dependencies.

```bash
git clone https://github.com/Damian200211/fluxdb.git
cd fluxdb
uv sync --locked
uv run fluxdb
```

Try storing a message, updating it, and then deleting it.

```text
fluxdb > SET message Hello World
OK
fluxdb > get message
Hello World
fluxdb > SET message Welcome back
OK
fluxdb > GET message
Welcome back
fluxdb > DEL message
1
fluxdb > GET message
(nil)
fluxdb > DEL message
0
fluxdb > EXIT
```

## Command reference

| Command | Behavior |
| --- | --- |
| `SET key value` | Creates or overwrites a key and prints `OK`. |
| `GET key` | Prints the stored value or `(nil)` if the key is missing. |
| `DEL key` | Prints `1` if the key was deleted or `0` if it was missing. |
| `EXIT` | Ends the session. Ctrl+C and end-of-file also exit cleanly. |

Command names are case-insensitive. Keys are case-sensitive and cannot contain whitespace in the CLI. For `SET`, the rest of the line after the key and separator becomes the value. Spaces within the value are preserved, and any quotation marks you type are stored literally.

Blank lines are ignored. Invalid commands print an error and leave the session open.

## Python API

Run `uv run python` from the project directory to try the storage engine directly.

```python
from fluxdb.storage import Storage

db = Storage()
db.set("language", "Python")
print(db.get("language"))  # Python

db.set("language", "C++")
print(db.get("language"))  # C++
print(db.delete("language"))  # 1
print(db.get("language"))  # None
```

Each `Storage` instance owns a separate dictionary. Key lookups, writes, and deletions take O(1) on average in the number of stored keys.

## How a command runs

1. [cli.py](src/fluxdb/cli.py) creates one `Storage` instance per session, reads input, and displays results.
2. [commands.py](src/fluxdb/commands.py) parses the input, validates the arguments, and calls the appropriate storage method.
3. [storage.py](src/fluxdb/storage.py) reads or modifies the dictionary. A missing lookup returns Python's `None`, which the CLI displays as `(nil)`.

## Development

[GitHub Actions](.github/workflows/ci.yml) runs formatting, linting, type checking, and tests on pull requests targeting `main` and pushes to `main`. To run the same checks locally, use the commands below.

```bash
uv sync --locked --dev
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src tests
uv run --locked pytest -v --cov=fluxdb --cov-branch --cov-report=term-missing
```

Use `uv run ruff format .` to apply formatting fixes. The [test suite](tests/) covers storage isolation, command validation, multi-command sessions, error recovery, and graceful shutdown.

## Roadmap

- [x] In-memory string storage and Python API
- [x] Command parser, command execution, and interactive CLI
- [x] Automated checks and branch coverage reporting
- [ ] **Next up** — append-only log for writes and deletes, startup replay, corruption handling, and log compaction
- [ ] Key expiration (TTL) and least recently used (LRU) eviction
- [ ] TCP server, non-blocking I/O, concurrent clients, and RESP2 support
- [ ] Performance benchmarks, memory tracking, monitoring dashboard, and Docker support

## Author

[Damian Le](https://github.com/Damian200211)
