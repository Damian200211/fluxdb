# FluxDB

[![FluxDB CI](https://github.com/Damian200211/fluxdb/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Damian200211/fluxdb/actions/workflows/ci.yml)

FluxDB is a Redis-inspired key-value database built from scratch in Python. It keeps string keys and values in memory for fast reads and records writes in an append-only file (AOF). On startup, FluxDB replays that file to restore the last recorded state.

I built FluxDB to learn how databases recover after a restart. You can inspect every write in a plain-text log and follow how the database rebuilds its state.

## Quick start

Use Python 3.15 or later and [uv](https://docs.astral.sh/uv/). FluxDB has no third-party runtime dependencies.

```bash
git clone https://github.com/Damian200211/fluxdb.git
cd fluxdb
uv sync --locked
uv run fluxdb
```

### Try a restart

Store a message, update it, and exit.

```text
fluxdb > SET message Hello World
OK
fluxdb > SET message Welcome back
OK
fluxdb > EXIT
```

Run `uv run fluxdb` again **from the same directory**. The CLI uses `fluxdb.aof` in the current working directory, so starting elsewhere can open a different database.

```text
fluxdb > GET message
Welcome back
fluxdb > DEL message
1
fluxdb > GET message
(nil)
fluxdb > EXIT
```

Run `cat fluxdb.aof` to inspect the log. If you started with a new file, it contains just these three records.

```jsonl
["SET", "message", "Hello World"]
["SET", "message", "Welcome back"]
["DEL", "message"]
```

Reads leave the log unchanged. On the next restart, replay applies both writes and then the deletion, so `GET message` still returns `(nil)`.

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

Use `Database` for persistence. Pass a file path and supply commands as lists of strings with uppercase command names. Run `uv run python` to try this example with a separate log.

```python
from pathlib import Path

from fluxdb.database import Database

path = Path("example.aof")
db = Database(path)
print(db.execute(["SET", "language", "Python"]))  # OK

reopened = Database(path)
print(reopened.execute(["GET", "language"]))  # Python
print(reopened.execute(["DEL", "language"]))  # 1
print(reopened.execute(["GET", "language"]))  # None
```

For an independent, in-memory store, use `Storage` directly. Its `set`, `get`, and `delete` methods operate on a Python dictionary and never access the log.

## How persistence works

1. **Startup.** The [CLI](src/fluxdb/cli.py) creates a [Database](src/fluxdb/database.py) with a fresh [Storage](src/fluxdb/storage.py) instance. A missing or empty log starts an empty database.
2. **Replay.** [AppendOnlyFile](src/fluxdb/persistence.py) reads one JSON array per line and applies commands in order without logging them again. Replay keeps the current database in memory and streams the history from disk.
3. **New commands.** The [command layer](src/fluxdb/commands.py) parses CLI input and validates arguments. For a valid `SET` or `DEL`, the database appends a record before changing memory. If the append raises an error, the in-memory change is skipped.

### Current limits

- Use one writer per log. Separate processes do not coordinate writes or refresh each other's in-memory state.
- FluxDB closes the file after each append but does not call `fsync()`. A power loss can lose recent writes. A malformed or truncated JSON record can prevent startup.
- Overwritten and deleted values remain readable in the log. The file grows with every write, increasing replay time. Avoid storing secrets in it.

## Development

[GitHub Actions](.github/workflows/ci.yml) runs formatting, linting, type checking, and tests on pull requests targeting `main` and pushes to `main`. To run the same checks locally, use the commands below.

```bash
uv sync --locked --dev
uv run --locked ruff format --check .
uv run --locked ruff check .
uv run --locked mypy src tests
uv run --locked pytest -v --cov=fluxdb --cov-branch --cov-report=term-missing
```

Use `uv run ruff format .` to apply formatting fixes. The [test suite](tests/) covers storage isolation, command validation, [CLI restarts](tests/test_cli.py), [ordered replay and special characters](tests/test_persistence.py), and [simulated write failures](tests/test_database.py).

## Roadmap

- [x] In-memory string storage and Python API
- [x] Command parser, command execution, and interactive CLI
- [x] Automated checks and branch coverage reporting
- [x] JSON Lines append-only log and automatic recovery on startup
- [ ] **Next up** — detect corrupt records and handle interrupted writes
- [ ] Configurable disk synchronization and log compaction
- [ ] Key expiration (TTL) and least recently used (LRU) eviction
- [ ] TCP server, non-blocking I/O, concurrent clients, and RESP2 support
- [ ] Performance benchmarks, memory tracking, monitoring dashboard, and Docker support

## Author

[Damian Le](https://github.com/Damian200211)
