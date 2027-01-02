from pathlib import Path

import pytest

from fluxdb.cli import main


def test_cli_exit(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == ""


def test_cli_set_and_get(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["SET name Damian", "Get name", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "OK\nDamian\n"


def test_cli_delete(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["SET name Damian", "DEL name", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "OK\n1\n"


def test_cli_missing_key(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["GET missing", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "(nil)\n"


def test_cli_empty_input(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["", "SET name Damian", "GET name", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "OK\nDamian\n"


def test_cli_invalid_command(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["UNKNOWN", "SET name Damian", "GET name", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "Error: Unknown command 'UNKNOWN'.\nOK\nDamian\n"


def test_cli_missing_delete(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    commands = iter(["Del missing", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "0\n"


@pytest.mark.parametrize("exception", [KeyboardInterrupt, EOFError])
def test_cli_graceful_exit(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    exception: type[BaseException],
    tmp_path: Path,
) -> None:
    def fake_input(prompt: str) -> str:
        raise exception()

    monkeypatch.setattr("builtins.input", fake_input)

    main(tmp_path / "test.aof")

    output = capsys.readouterr()
    assert output.out == "\n"


def test_cli_persists_across_restarts(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    path = tmp_path / "test.aof"
    commands = iter(["SET name Damian", "EXIT"])

    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(path)

    original_contents = path.read_bytes()

    output = capsys.readouterr()
    assert output.out == "OK\n"

    commands = iter(["GET name", "EXIT"])
    monkeypatch.setattr("builtins.input", lambda _: next(commands))

    main(path)

    output = capsys.readouterr()
    assert output.out == "Damian\n"

    assert path.read_bytes() == original_contents
