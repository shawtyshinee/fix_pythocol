import allure
from ..core import IExecutionReportContext
from src.fix.message import Message
from src.utils import attach_message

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

    def __delete_tags(self, tags_to_delete: list[int | str]) -> None:
        for tag in tags_to_delete:
            if self.message.get(tag):
                self.message.pop(tag)

    def __check_mandatory_tags(self) -> None:
        __mandatory_tags = [6, 14, 17, 37, 39, 54, 150, 151]
        for tag in __mandatory_tags:
            if not self.message.get(tag):
                raise MandatoryTagIsAbsent(f"Mandatory Tag {tag} is absent!")

    def __update_tags(self, **tags) -> None:
            self.message.update(**tags)
            self.__delete_tags(
                [7, 16, 36, 45, 98, 102, 108, 112, 123, 141, 148, 262, 263, 264, 265,
                 267, 268, 269, 270, 271, 279, 371, 372, 373, 379, 380, 434, 553, 554, 789]
            )
            self.__check_mandatory_tags()
            attach_message(
                message=self.message, 
                name=f"OrdStatus='{self.message.get(39)}' ExecType='{self.message.get(150)}'"
            )

    def new(self, **tags) -> Message:
        """OrdStatus=0, ExecType=0"""
        with allure.step("Execution Report: New"):
            self.__update_tags(OrdStatus="0", ExecType="0", **tags)
        return self.message

    def pending_new(self, **tags) -> Message:
        """OrdStatus=A, ExecType=A"""
        with allure.step("Execution Report: Pending New"):
            self.__update_tags(OrdStatus="A", ExecType="A", **tags)
        return self.message

    def fulfill(self, **tags) -> Message:
        """OrdStatus=2, ExecType=F"""
        with allure.step("Execution Report: Fill Order"):
            self.__update_tags(OrdStatus="2", ExecType="F", **tags)
        return self.message

    def partfill(self, **tags) -> Message:
        """OrdStatus=1, ExecType=F"""
        with allure.step("Execution Report: Partially Fill Order"):
            self.__update_tags(OrdStatus="1", ExecType="F", **tags)
        return self.message

    def pending_cancel(self, **tags) -> Message:
        """OrdStatus=6, ExecType=6"""
        with allure.step("Execution Report: Pending Cancel"):
            self.__update_tags(OrdStatus="6", ExecType="6", **tags)
        return self.message

    def cancel(self, **tags) -> Message:
        """OrdStatus=4, ExecType=4"""
        with allure.step("Execution Report: Canceled"):
            self.__update_tags(OrdStatus="4", ExecType="4", **tags)
        return self.message

    def reject(self, **tags) -> Message:
        """OrdStatus=8, ExecType=8"""
        with allure.step("Execution Report: Rejected"):
            self.__update_tags(OrdStatus="8", ExecType="8", **tags)
        return self.message

    def pending_replace(self, **tags) -> Message:
        """OrdStatus=E, ExecType=E"""
        with allure.step("Execution Report: Pending Replace"):
            self.__update_tags(OrdStatus="E", ExecType="E", **tags)
        return self.message

    def replaced(self, **tags) -> Message:
        """OrdStatus=5, ExecType=5"""
        with allure.step("Execution Report: Replaced"):
            self.__update_tags(OrdStatus="5", ExecType="5", **tags)
        return self.message
