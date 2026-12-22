from src.fix.message import Message

__all__ = [
    "IOrderContext"
]


class IOrderContext:
    def new(self, **tags) -> Message:
        raise NotImplementedError

    def cancel(self, **tags) -> Message:
        raise NotImplementedError

    def replace(self, **tags) -> Message:
        raise NotImplementedError
