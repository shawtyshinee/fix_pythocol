import itertools
import os
import time
import typing as t 
from datetime import datetime, timezone

import allure
import quickfix as fix

from .application import Application
from src.utils.allure_reporting import (
    attach_message, 
    attach_messages
)
from .exception import MessageNotFound
from .helpers import (
    _get_session_settings,
    _wait_session_login
)
from .message import Message

__all__ = [
    "Acceptor"
]


class Acceptor:
    def __init__(self, fix_version: t.Literal['FIX.4.4', 'FIX.5.0', 'FIXT.1.1', 'FIX.4.2'], sender_id: str, target_id: str, port: int, **config):
        self.session = fix.SessionID(fix_version, sender_id, target_id)

        settings = _get_session_settings(
            BeginString=fix_version,
            ConnectionType="acceptor",
            DataDictionary=f"{os.path.dirname(__file__)}/static/{fix_version.replace('.', '')}.xml",
            SocketAcceptPort=port,
            TargetCompID=target_id,
            SenderCompID=sender_id,
            ResetOnLogon='Y',
            **config
        )

        self._settings = settings
        self._store_factory = fix.FileStoreFactory(settings)
        self._log_factory = fix.FileLogFactory(settings)
        self._application = Application(fix_version)
        self._acceptor = fix.SocketAcceptor(self._application, self._store_factory, settings, self._log_factory)

    def start(self) -> None:
        with allure.step("Start acceptor and wait for FIX logon"):
            try:
                self._acceptor.start()
                _wait_session_login(self._application.get_session())
                self._application.run()
            except Exception:
                self._acceptor.stop()
                raise

    def stop(self) -> None:
        with allure.step("Stop acceptor"):
            try:
                self._acceptor.stop()
                self._application.stop()
            except Exception:
                raise

    def send(self, message: Message) -> None:
        with allure.step("Send FIX message from acceptor"):
            if not message.is_string():
                required_fields = {
                    8: self.session.getBeginString().getValue(),
                    49: self.session.getSenderCompID().getValue(),
                    56: self.session.getTargetCompID().getValue(),
                }
                for tag, value in required_fields.items():
                    if tag not in message.model_dump(use_tag_id=True):
                        message.update({tag: value})
                if 60 not in message.model_dump(use_tag_id=True):
                    message.update({60: datetime.now(timezone.utc).strftime("%Y%m%d-%H:%M:%S")})

            attach_message(message, "Acceptor outgoing message")
            self._application.send(message)

    def add_rule(self, condition: t.Callable[[Message], bool], scenario: t.Callable[[Application, Message], None]) -> None:
        with allure.step("Register acceptor response rule"):
            self._application.add_rule_scenario(condition, scenario)

    def add_default_response(self, message: Message) -> None:
        with allure.step("Register acceptor default response"):
            attach_message(message, "Acceptor default response")
            self._application.add_default_response(message)

    def wait_message(self, message_count: int = 1, timeout: int = 5, condition: t.Callable[[t.List[Message]], bool] = None) -> t.List[Message]:
        with allure.step(f"Acceptor waits for {message_count} application message(s)"):
            sleeping_second = 0.3
            wait_message_iteration = timeout / sleeping_second
            count = itertools.count()
            while next(count) <= wait_message_iteration:
                try:
                    messages = self._application.pop_received_message(message_count)
                    if condition is None or condition(messages):
                        attach_messages(messages, "Acceptor received message")
                        return messages
                    time.sleep(sleeping_second)
                except MessageNotFound:
                    time.sleep(sleeping_second)
            raise MessageNotFound("message not found") # PLACEHOLDER
