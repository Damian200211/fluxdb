class Storage:
    def __init__(self) -> None:
        self.data: dict[str, str] = {}

    def set(self, key: str, value: str) -> None:
        # Store the key-value pair in the storage
        self.data[key] = value

    def get(self, key: str) -> str | None:
        # Retrieve the value associated with the key from the storage
        return self.data.get(key)

    def delete(self, key: str) -> int:
        # Remove the key-value pair from the storage
        if key in self.data:
            del self.data[key]
            return 1
        return 0
