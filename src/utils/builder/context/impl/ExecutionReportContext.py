from ..core import IExecutionReportContext
from src.fix.message import Message

__all__ = [
    "ExecutionReportContext"
]


class MandatoryTagIsAbsent(Exception):
    pass


class ExecutionReportContext(IExecutionReportContext):
    def __init__(self, message: Message) -> None:
        self.message = message

    def __call__(self) -> Message:
        return self.message

    def __delete_tags(self, tags_to_delete: list[int | str]):
        for tag in tags_to_delete:
            if self.message.get(tag):
                self.message.pop(tag)

    def __check_mandatory_tags(self) -> None:
        __mandatory_tags = [6, 14, 17, 37, 39, 54, 150, 151]
        for tag in __mandatory_tags:
            if not self.message.get(tag):
                raise MandatoryTagIsAbsent(f"Mandatory Tag {tag} is absent!")

    def __update_tags(self, **tags):
            self.message.update(**tags)
            self.__delete_tags(
                [7, 16, 36, 45, 98, 102, 108, 112, 123, 141, 148, 262, 263, 264, 265,
                 267, 268, 269, 270, 271, 279, 371, 372, 373, 379, 380, 434, 553, 554, 789]
            )
            self.__check_mandatory_tags()
    
    def new(self, **tags) -> Message:
        self.__update_tags(OrdStatus="0", ExecType="0", **tags)
        return self.message

    def pending_new(self, **tags) -> Message:
        self.__update_tags(OrdStatus="A", ExecType="A", **tags)
        return self.message

    def fulfill(self, **tags) -> Message:
        self.__update_tags(OrdStatus="2", ExecType="F", **tags)
        return self.message

    def partfill(self, **tags) -> Message:
        self.__update_tags(OrdStatus="1", ExecType="F", **tags)
        return self.message

    def pending_cancel(self, **tags) -> Message:
        self.__update_tags(OrdStatus="6", ExecType="6", **tags)
        return self.message

    def cancel(self, **tags) -> Message:
        self.__update_tags(OrdStatus="4", ExecType="4", **tags)
        return self.message

    def reject(self, **tags) -> Message:
        self.__update_tags(OrdStatus="8", ExecType="8", **tags)
        return self.message

    def pending_replace(self, **tags) -> Message:
        self.__update_tags(OrdStatus="E", ExecType="E", **tags)
        return self.message
