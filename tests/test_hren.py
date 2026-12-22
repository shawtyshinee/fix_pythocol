import allure
import pytest

from src import (
    ExecutionReportContext, 
    Message, 
    OrderContext, 
    build_default_fix_message,
    Acceptor,
    Initiator
)

from tests.helpers import assert_fix_message


def test_hren(initiator: Initiator, acceptor: Acceptor) -> None:
    order_check_request = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1))
    print(order_check_request.new())
    