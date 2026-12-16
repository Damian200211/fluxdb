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


def test_multiple_keys() -> None:
    db = Storage()
    db.set("key1", "value1")
    db.set("key2", "value2")
    assert db.get("key1") == "value1"
    assert db.get("key2") == "value2"


def test_delete_preserves_other_keys() -> None:
    db = Storage()
    db.set("key1", "value1")
    db.set("key2", "value2")
    db.delete("key1")
    assert db.get("key1") is None
    assert db.get("key2") == "value2"


def test_empty_key() -> None:
    db = Storage()
    db.set("", "empty_key_value")
    assert db.get("") == "empty_key_value"
    assert db.delete("") == 1
    assert db.get("") is None


def test_update_to_empty_value() -> None:
    db = Storage()
    db.set("key", "value")
    db.set("key", "")
    assert db.get("key") == ""
