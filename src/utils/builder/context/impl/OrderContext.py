import allure
from datetime import datetime, timezone

from ..core import IOrderContext
from src.allure_reporting import attach_message
from src.message import Message

__all__ = [
    "OrderContext"
]

class OrderContext(IOrderContext):
    """Build outgoing new-order and cancel requests around a Message.

    Methods accept an optional mapping of tag IDs or names and keyword fields,
    mutate the wrapped message, and return this context. Call the context to
    obtain the message. Supply all fields required by the FIX counterparty.
    """

    def _request(self, msg_type, fields=None, **tags):
        with allure.step(f"Build {'new order' if msg_type == 'D' else 'cancel'} request"):
            self._update(fields, **tags)
            version = self.message.get(8) or "FIX.4.4"
            early = version in ("FIX.4.0", "FIX.4.1")
            legacy = version in ("FIX.4.0", "FIX.4.1", "FIX.4.2")
            forbidden = {39, 150, 17, 20, 14, 6, 31, 32, 151, 103}
            forbidden |= {41, 37} if msg_type == "D" else {21, 40, 44, 59, 99, 126, 432}
            if early:
                forbidden |= {60, 432}
            if legacy:
                forbidden |= {453, 448, 447, 452, 1128}
            else:
                forbidden |= {109, 76}
            if version == "FIX.4.0":
                forbidden.add(152)
            for tag in forbidden:
                if self.message.get(tag) is not None:
                    self.message.pop(tag)
            if legacy and self.message.model_dump_parties():
                self.message.pop("party_value")
            defaults = {}
            if not early and self.message.get(60) is None:
                defaults[60] = datetime.now(timezone.utc).strftime("%Y%m%d-%H:%M:%S.%f")[:-3]
            if msg_type == "D" and version.startswith("FIX.4.") and self.message.get(21) is None:
                defaults[21] = "1"
            self.message.update(defaults)
            self.message.update({35: msg_type})
            attach_message(self.message, "Built order request")
            return self

    def new(self, fields=None, **tags) -> Message:
        """Build a NewOrderSingle request (MsgType D)."""
        return self._request("D", fields, **tags)

    def cancel(self, fields=None, **tags) -> Message:
        """Build an OrderCancelRequest (MsgType F)."""
        return self._request("F", fields, **tags)
