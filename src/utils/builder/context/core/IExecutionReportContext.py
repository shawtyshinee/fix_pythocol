from src.fix.message import Message

__all__ = [
    "IExecutionReportContext"
]



class IExecutionReportContext:
    def new(self, **tags) -> Message:
        raise NotImplementedError

    def pending_new(self, **tags) -> Message:
        raise NotImplementedError

    def fulfill(self, **tags) -> Message:
        raise NotImplementedError

    def partfill(self, **tags) -> Message:
        raise NotImplementedError

    def pending_cancel(self, **tags) -> Message:
        raise NotImplementedError

    def cancel(self, **tags) -> Message:
        raise NotImplementedError

    def reject(self, **tags) -> Message:
        raise NotImplementedError

    def pending_replace(self, **tags) -> Message:
        raise NotImplementedError

    def replaced(self, **tags) -> Message:
        raise NotImplementedError
