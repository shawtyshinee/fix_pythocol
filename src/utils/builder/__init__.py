"""
FIX message Builder and its Contexts(Directors). Main scenarios listed bellow. 
To learn about methods' signatures see Classes docstrings 


1. New Order
- New Order Single → New.
- New Order Single → Pending New → New.
- New Order Single → Rejected.
- New Order Single → Pending New → Rejected.

2. Fill Order
- New → Fill.
- New → Partially Fill → Fill.
- New → Partially Fill → Partially Fill → Fill.
- Replaced → Fill.
- Replaced → Partially Fill → Fill.
- Replaced → Partially Fill → Partially Fill → Fill.

3. Cancel
Cancel New Order:
- New → Canceled.
- New → Pending Cancel → Canceled.
Cancel Partially Filled Order
- New → Partially Fill → Canceled.
- New → Partially Fill → Pending Cancel → Canceled.
Cancel Replaced Order
- Replaced → Canceled.
- Replaced → Pending Cancel → Canceled.
- Replaced → Partially Fill → Canceled.
- Replaced → Partially Fill → Pending Cancel → Canceled.
Cancel During Pending Cancel (Race Condition):
- New → Pending Cancel → Partially Fill → Canceled.
- New → Pending Cancel → Fill.
- New → Partially Fill → Pending Cancel → Fill.
- Replaced → Pending Cancel → Partially Fill → Canceled.
- Replaced → Pending Cancel → Fill.

4. Replace
Replace New Order:
- New → Replaced.
- New → Pending Replace → Replaced.
Replace Partially Filled Order
- New → Partially Fill → Replaced.
- New → Partially Fill → Pending Replace → Replaced.
Replace Order Multiple Times
- Replaced → Replaced.
- Replaced → Pending Replace → Replaced.
- Replaced → Partially Fill → Replaced.
- Replaced → Partially Fill → Pending Replace → Replaced.
Execution During Pending Replace (Race Condition):
- New → Pending Replace → Partially Fill → Replaced.
- New → Pending Replace → Fill.
- New → Partially Fill → Pending Replace → Partially Fill → Replaced.
- New → Partially Fill → Pending Replace → Fill.
- Replaced → Pending Replace → Partially Fill → Replaced.
- Replaced → Pending Replace → Fill.

5. Combined Scenarios
- New → Replaced → Partially Fill → Replaced → Fill.
- New → Partially Fill → Replaced → Partially Fill → Canceled.
- New → Pending Replace → Replaced → Pending Cancel → Canceled.
- New → Partially Fill → Pending Replace → Replaced → Pending Cancel → Canceled.
- New → Pending Replace → Partially Fill → Replaced → Pending Cancel → Partially Fill → Canceled.
- New → Pending Replace → Replaced → Pending Replace → Replaced → Fill.
- New → Pending Replace → Replaced → Pending Cancel → Fill.
"""
from .default_message_builder import build_default_fix_message
from .context import (
    IOrderContext,
    IExecutionReportContext,
    OrderContext,
    ExecutionReportContext
)

__all__ = [
    "build_default_fix_message",
    "IOrderContext",
    "IExecutionReportContext",
    "OrderContext",
    "ExecutionReportContext"
]
