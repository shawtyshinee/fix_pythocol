import allure
from ..core import IOrderContext
from src.fix.message import Message
from src.utils import attach_message

__all__ = [
    "OrderContext"
]


class OrderContext(IOrderContext):
    def __init__(self, message: Message) -> None:
        self.message = message

    def __call__(self) -> Message:
        return self.message

    def __update_tags(self, **tags):
            self.message.update(**tags)
    
    def __delete_tags(self, tags_to_delete: list[int | str]):
        for tag in tags_to_delete:
            if self.message.get(tag):
                self.message.pop(tag)

    def new(self, **tags) -> Message:
        """MsgType=D"""
        with allure.step("Order Single New"):
            self.__update_tags(MsgType="D", **tags)
            self.__delete_tags([39, 150, 17, 20, 14, 6, 31, 32, 151, 103, 41, 37])
            attach_message(self.message, "MsgType='D'")
        return self.message

    def cancel(self, **tags) -> Message:
        """MsgType=F"""
        with allure.step("Order Cancel Request"):
            self.__update_tags(MsgType="F", **tags)
            self.__delete_tags(
                [39, 150, 17, 20, 14, 6, 31, 32, 151, 
                 103, 21, 40, 44, 59, 99, 126, 432]
            )
            attach_message(self.message, "MsgType='F'")
        return self.message

    def replace(self, **tags) -> Message:
        """MsgType=G"""
        with allure.step("Order Replace Request"):
            self.__update_tags(MsgType="G", **tags)
            self.__delete_tags(
                [6, 7, 14, 16, 17, 31, 32, 36, 39, 45, 98, 102, 
                 103, 108, 112, 123, 141, 148, 150, 151, 198, 262, 
                 263, 264, 265, 267, 268, 269, 270, 271, 279, 371, 
                 372, 373, 379, 380, 434, 553, 554, 636, 789]
            )
            attach_message(self.message, "MsgType='G'")
        return self.message
