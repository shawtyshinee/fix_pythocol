import allure
from src.fix import (
    SOH,
    Message
)

__all__ = [
    "attach_message"
    "attach_messages"
]


def attach_message(message: Message, name: str) -> None:
    text = repr(message).replace(SOH, "\n").rstrip("\n")
    if not message.is_string():
        parties = message.model_dump_parties(use_tag_id=True)
        if parties:
            text += f"\nParty groups: {parties}"
    allure.attach(text, name=name, attachment_type=allure.attachment_type.TEXT)


def attach_messages(messages: list[Message], name: str) -> None:
    for index, message in enumerate(messages, start=1):
        attach_message(message, f"{name} {index}")
