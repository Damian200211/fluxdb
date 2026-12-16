# FluxDB

FluxDB is an in-memory key-value database built from scratch in Python, inspired by Redis.

I started this project to better understand how databases work under the hood. My goal is to implement the core components of a database myself, from basic key-value storage to networking, concurrency, memory management, and persistence.

## Features

- In-memory key-value storage
- Insert and overwrite values
- Retrieve values by key
- Delete existing keys
- Independent storage instances
- Static type annotations

## Getting Started

### Requirements

- Python 3.15+
- [uv](https://docs.astral.sh/uv/)

### Installation

Clone the repository and navigate to the project directory.

```bash
git clone https://github.com/Damian200211/fluxdb.git
cd fluxdb
```

Install dependencies and create the virtual environment.

```bash
uv sync
```

## Usage

Start a Python interpreter using the project's virtual environment.

```bash
uv run python
```

```python
from fluxdb.storage import Storage

db = Storage()

# Store key-value pairs
db.set("name", "Damian")
db.set("language", "Python")

# Retrieve a value
print(db.get("name"))  # Damian

# Update an existing value
db.set("language", "C++")
print(db.get("language"))  # C++

# Delete a key
print(db.delete("name"))  # 1

# Retrieve a missing key
print(db.get("name"))  # None
```

## Supported Operations

| Operation | Description | Average Time Complexity |
|-----------|-------------|-------------------------|
| `set(key, value)` | Insert or update a value | O(1) |
| `get(key)` | Retrieve a value by key | O(1) |
| `delete(key)` | Remove a key-value pair | O(1) |

## Project Structure

```text
fluxdb/
├── src/
│   └── fluxdb/
│       ├── __init__.py
│       └── storage.py
├── tests/
│   └── test_storage.py
├── .gitignore
├── .python-version
├── pyproject.toml
├── README.md
└── uv.lock
```

## Development

Run unit tests:

```bash
uv run pytest
```

Check code quality:

```bash
uv run ruff check .
```

Format code:

```bash
uv run ruff format .
```

Run static type checking:

```bash
uv run mypy src
```

## Roadmap

### Phase 1 — Storage Engine

- [x] In-memory key-value storage
- [x] Set, get, and delete operations
- [x] Type annotations
- [x] Unit testing
- [x] Edge case testing
- [x] 100% statement and branch coverage for the storage module

### Phase 2 — Database Functionality

- [ ] Interactive command-line interface
- [ ] Command parser
- [ ] Key expiration (TTL)
- [ ] LRU cache eviction

### Phase 3 — Networking

- [ ] TCP server
- [ ] Non-blocking I/O
- [ ] Concurrent client connections
- [ ] Redis Serialization Protocol (RESP2) support

### Phase 4 — Persistence

- [ ] Append-only file (AOF)
- [ ] Database recovery
- [ ] Log compaction

### Phase 5 — Performance and Monitoring

- [ ] Performance benchmarking
- [ ] Memory usage tracking
- [ ] Real-time monitoring dashboard
- [ ] Docker support
- [ ] CI/CD with GitHub Actions

## Technologies

- Python
- uv
- Pytest
- Ruff
- Mypy

## Project Status

FluxDB is currently in early development. The basic storage engine is
implemented, and additional functionality will be added incrementally.

## Author

Damian Le