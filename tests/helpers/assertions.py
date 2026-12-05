from src import Message

__all__ = [
    "assert_fix_message"
]


def assert_fix_message(message: Message, **fields) -> None:
    """Assert that a FIX message contains the given field names and values."""
    actual_fields = message.model_dump()
    for name, expected in fields.items():
        assert name in actual_fields, f"FIX field {name!r} is missing"
        actual = actual_fields[name]
        assert actual == expected, f"FIX field {name!r}: expected {expected!r}, got {actual!r}"
