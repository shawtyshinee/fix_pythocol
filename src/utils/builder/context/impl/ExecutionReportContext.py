import allure
from datetime import datetime, timezone

from ..core import IExecutionReportContext
from src.allure_reporting import attach_message
from src.message import Message

__all__ = [
    "ExecutionReportContext"
]


class ExecutionReportContext(IExecutionReportContext):
    """Apply execution-report states to a message and return it with ``()``.

    State methods accept an optional mapping of tag IDs/names and keyword
    fields. They mutate the wrapped message and return this context. Tag 8
    selects the FIX version; an absent tag uses FIX 4.4 status conventions.
    Supply the remaining fields required by the counterparty.
    """

    def _state(self, status, fields=None, **tags) -> Message:
        states = {"0": "new", "1": "partially filled", "2": "filled", "4": "canceled",
                  "8": "rejected", "A": "pending new", "6": "pending cancel", "E": "pending replace"}
        with allure.step(f"Build {states[status]} execution report"):
            self._update(fields, **tags)
            version = self.message.get(8) or "FIX.4.4"
            if status == "E" and version in ("FIX.4.0", "FIX.4.1"):
                raise ValueError(f"Pending replace is not defined in {version}")
            exec_type = status
            legacy = version in ("FIX.4.0", "FIX.4.1", "FIX.4.2")
            if status in ("1", "2") and not legacy:
                exec_type = "F"
            state_fields = {35: "8", 39: status}
            forbidden = {21, 40, 44, 59, 99, 126, 432}
            if legacy:
                forbidden |= {453, 448, 447, 452, 1128}
            else:
                forbidden |= {20, 109, 76}
            if version == "FIX.4.0":
                forbidden |= {150, 151, 152}
            if status not in ("4", "6", "E"):
                forbidden.add(41)
            if status != "8":
                forbidden.add(103)
            if not legacy and status not in ("1", "2"):
                forbidden |= {31, 32}
            for tag in forbidden:
                if self.message.get(tag) is not None:
                    self.message.pop(tag)
            if legacy and self.message.model_dump_parties():
                self.message.pop("party_value")
            if version == "FIX.4.0":
                if self.message.get(150) is not None:
                    self.message.pop(150)
            else:
                state_fields[150] = exec_type
            if version in ("FIX.4.0", "FIX.4.1", "FIX.4.2") and self.message.get(20) is None:
                state_fields[20] = "0"
            if legacy and status not in ("1", "2"):
                state_fields.update({31: "0", 32: "0"})
            if version in ("FIX.4.2", "FIX.4.3", "FIX.4.4") and self.message.get(60) is None:
                state_fields[60] = datetime.now(timezone.utc).strftime("%Y%m%d-%H:%M:%S.%f")[:-3]
            for tag in (14, 6):
                if status in ("0", "A") or self.message.get(tag) is None:
                    state_fields[tag] = "0"
            if version != "FIX.4.0" and status in ("0", "A") and self.message.get(38) is not None:
                state_fields[151] = self.message.get(38)
            if version != "FIX.4.0" and status in ("2", "4", "8"):
                state_fields[151] = "0"
            self.message.update(state_fields)
            attach_message(self.message, "Built execution report")
            return self

    def new(self, fields=None, **tags) -> Message:
        """Set the report state to new."""
        return self._state("0", fields, **tags)

    def fulfill(self, fields=None, **tags) -> Message:
        """Set the report state to filled; ``fullfil`` is an alias."""
        return self._state("2", fields, **tags)

    fullfil = fulfill

    def partfill(self, fields=None, **tags) -> Message:
        """Set the report state to partially filled; ``partial_fill`` is an alias."""
        return self._state("1", fields, **tags)

    partial_fill = partfill

    def cancel(self, fields=None, **tags) -> Message:
        """Set the report state to canceled."""
        return self._state("4", fields, **tags)

    def reject(self, fields=None, **tags) -> Message:
        """Set the report state to rejected."""
        return self._state("8", fields, **tags)

    def pending_new(self, fields=None, **tags) -> Message:
        """Set the report state to pending new."""
        return self._state("A", fields, **tags)

    def pending_cancel(self, fields=None, **tags) -> Message:
        """Set the report state to pending cancel."""
        return self._state("6", fields, **tags)

    def pending_replace(self, fields=None, **tags) -> Message:
        """Set pending replace; raise ValueError for FIX 4.0 or FIX 4.1."""
        return self._state("E", fields, **tags)
