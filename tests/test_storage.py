from fluxdb.storage import Storage


def test_set_and_get() -> None:
    db = Storage()
    db.set("name", "Damian")
    assert db.get("name") == "Damian"


def test_delete() -> None:
    db = Storage()
    db.set("name", "Damian")
    assert db.delete("name") == 1
    assert db.get("name") is None
    assert db.delete("name") == 0


def test_overwrite() -> None:
    db = Storage()
    db.set("name", "Damian")
    db.set("name", "John")
    assert db.get("name") == "John"


def test_get_missing() -> None:
    db = Storage()
    assert db.get("missing_key") is None


def test_delete_missing() -> None:
    db = Storage()
    assert db.delete("missing_key") == 0


def test_empty_string() -> None:
    db = Storage()
    db.set("empty", "")
    assert db.get("empty") == ""


def test_independent_instances() -> None:
    db1 = Storage()
    db2 = Storage()
    db1.set("key1", "value1")
    assert db1.get("key1") == "value1"
    assert db2.get("key1") is None
