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


@pytest.fixture(autouse=True)
def suite() -> None:
    allure.dynamic.suite("Context")


@allure.title("Test Order New")
def test_order_new(initiator: Initiator, acceptor: Acceptor) -> None:
    order_check_request = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1))
    order_check_request = order_check_request.new(
        OrderQty=order_check_request().OrderQty * order_check_request().Price * 10
    )

    with allure.step("1. Send Order New"):
        initiator.send(order_check_request())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order_check_request().ClOrdID)
        assert_fix_message(message[0], Symbol=order_check_request().Symbol, ClOrdID=order_check_request().ClOrdID)

    with allure.step("2. Send Execution Report New"):
        order_exec_report = ExecutionReportContext(
            Message(
                Symbol=order_check_request().Symbol,
                ClOrdID=order_check_request().ClOrdID,
                OrderQty=order_check_request().OrderQty,
                Side=order_check_request().Side,
                OrderID="order-1",
                ExecID="exec-1"
            )
        ).new()
        acceptor.send(order_exec_report())

        message_exec_report = initiator.wait_message(timeout=10, 
            condition=lambda x: x[0].MsgType == order_exec_report().MsgType and x[0].ExecType == "0" and x[0].OrdStatus == "0" and x[0].ClOrdID == order_exec_report().ClOrdID
        )
        assert_fix_message(
            message=message_exec_report[0], Symbol=order_check_request().Symbol,
            MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order_check_request().ClOrdID
        )


@allure.title("Test Order Fullfill")
def test_new_fulfill(initiator: Initiator, acceptor: Acceptor) -> None:
    order = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1)).new()
    with allure.step("1. Send Order New"):
        initiator.send(order())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="D", Symbol="AAPL", ClOrdID=order().ClOrdID)

    with allure.step("2. Send Execution Report New"):
        report = ExecutionReportContext(
            Message(
                Symbol=order().Symbol, 
                ClOrdID=order().ClOrdID, 
                OrderQty=order().OrderQty,
                Side=order().Side, 
                OrderID="order-1", 
                ExecID="exec-1"
            )
        ).new()
        
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order().ClOrdID)

    with allure.step("3. Send Execution Report FullFill"):
        report.fulfill(ExecID="exec-2", LastQty=10, LastPx=55.1, CumQty=10, AvgPx=55.1)
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="F", OrdStatus="2", CumQty="10", LeavesQty="0")


@allure.title("Test Order Partfill + Fullfill")
def test_new_partfill_fulfill(initiator: Initiator, acceptor: Acceptor) -> None:
    order = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1)).new()
    
    with allure.step("1. Send Order New"):
        initiator.send(order())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="D", Symbol="AAPL", ClOrdID=order().ClOrdID)
    
    with allure.step("2. Send Execution Report New"):
        report = ExecutionReportContext(
            Message(
                Symbol=order().Symbol, 
                ClOrdID=order().ClOrdID, 
                OrderQty=order().OrderQty,
                Side=order().Side, 
                OrderID="order-1", 
                ExecID="exec-1"
            )
        ).new()
        
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order().ClOrdID)
    
    with allure.step("3. Send Execution Report PartFill"):
        report.partfill(ExecID="exec-2", LastQty=4, LastPx=55.1, CumQty=4, AvgPx=55.1, LeavesQty=6)
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="F", OrdStatus="1", CumQty="4", LeavesQty="6")

    with allure.step("4. Send Execution Report FullFill"):
        report.fulfill(ExecID="exec-3", LastQty=6, LastPx=55.1, CumQty=10, AvgPx=55.1)
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="F", OrdStatus="2", CumQty="10", LeavesQty="0")


@allure.title("Test Order Partfill + Cancel")
def test_new_partfill_cancel(initiator: Initiator, acceptor: Acceptor) -> None:
    order = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1)).new()
    
    with allure.step("1. Send Order New"):
        initiator.send(order())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="D", Symbol="AAPL", ClOrdID=order().ClOrdID)

    with allure.step("2. Send Execution Report New"):
        report = ExecutionReportContext(
            Message(
                Symbol=order().Symbol, 
                ClOrdID=order().ClOrdID, 
                OrderQty=order().OrderQty,
                Side=order().Side, 
                OrderID="order-1", 
                ExecID="exec-1"
            )
        ).new()
        
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order().ClOrdID)

    with allure.step("3. Send Execution Report PartFill"):
        report.partfill(ExecID="exec-2", LastQty=4, LastPx=55.1, CumQty=4, AvgPx=55.1, LeavesQty=6)
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="F", OrdStatus="1", CumQty="4", LeavesQty="6")

    with allure.step("4. Send Order Cancel"):
        cancel = OrderContext(Message(Symbol=order().Symbol, Side=order().Side, OrderQty=order().OrderQty))
        cancel.cancel(ClOrdID=order().ClOrdID + "-cancel", OrigClOrdID=order().ClOrdID)
        initiator.send(cancel())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == cancel().ClOrdID)
        assert_fix_message(message[0], MsgType="F", ClOrdID=cancel().ClOrdID, OrigClOrdID=order().ClOrdID)

    with allure.step("5. Send Execution Report Cancel"):
        report.cancel(ExecID="exec-3", ClOrdID=cancel().ClOrdID, OrigClOrdID=order().ClOrdID)
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == cancel().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="4", OrdStatus="4", CumQty="4", LeavesQty="0")


@allure.title("Test Order Cancel")
def test_new_cancel(initiator: Initiator, acceptor: Acceptor) -> None:
    order = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1)).new()
    
    with allure.step("1. Send Order New"):
        initiator.send(order())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="D", Symbol="AAPL", ClOrdID=order().ClOrdID)

    with allure.step("2. Send Execution Report New"):
        report = ExecutionReportContext(
            Message(
                Symbol=order().Symbol, 
                ClOrdID=order().ClOrdID, 
                OrderQty=order().OrderQty,
                Side=order().Side, 
                OrderID="order-1", 
                ExecID="exec-1"
            )
        ).new()

        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order().ClOrdID)
    
    with allure.step("3. Send Order Cancel"):
        cancel = OrderContext(Message(Symbol=order().Symbol, Side=order().Side, OrderQty=order().OrderQty))
        cancel.cancel(ClOrdID=order().ClOrdID + "-cancel", OrigClOrdID=order().ClOrdID)
        initiator.send(cancel())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == cancel().ClOrdID)
        assert_fix_message(message[0], MsgType="F", ClOrdID=cancel().ClOrdID, OrigClOrdID=order().ClOrdID)

    with allure.step("4. Send Execution Report Cancel"):
        report.cancel(ExecID="exec-2", ClOrdID=cancel().ClOrdID, OrigClOrdID=order().ClOrdID)
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == cancel().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="4", OrdStatus="4", CumQty="0", LeavesQty="0")


@allure.title("Test Order Reject")
def test_new_reject(initiator: Initiator, acceptor: Acceptor) -> None:
    order = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1)).new()

    with allure.step("1. Send Order New"):
        initiator.send(order())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="D", Symbol="AAPL", ClOrdID=order().ClOrdID)

    with allure.step("2. Send Execution Report New"):
        report = ExecutionReportContext(
            Message(
                Symbol=order().Symbol, 
                ClOrdID=order().ClOrdID, 
                OrderQty=order().OrderQty,
                Side=order().Side, 
                OrderID="order-1", 
                ExecID="exec-1"
            )
        ).new()
        
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order().ClOrdID)

    with allure.step("3. Send Execution Report Reject"):
        report.reject(ExecID="exec-2", OrdRejReason="0")
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="8", OrdStatus="8", OrdRejReason="0", LeavesQty="0")


@allure.title("Test Order Pending")
@pytest.mark.parametrize("state, exec_type, ord_status", [("pending_new", "A", "A"),
                                                          ("pending_cancel", "6", "6"),
                                                          ("pending_replace", "E", "E")])
def test_pending_execution_report(initiator: Initiator, acceptor: Acceptor, state, exec_type, ord_status) -> None:
    order = OrderContext(build_default_fix_message(symbol_name="AAPL", quantity=10, price=55.1)).new()

    with allure.step("1. Send Order New"):
        initiator.send(order())
        message = acceptor.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="D", Symbol="AAPL", ClOrdID=order().ClOrdID)

    with allure.step("2. Send Execution Report New"):
        report = ExecutionReportContext(
            Message(
                Symbol=order().Symbol, 
                ClOrdID=order().ClOrdID, 
                OrderQty=order().OrderQty,
                Side=order().Side, 
                OrderID="order-1", 
                ExecID="exec-1"
            )
        ).new()
        
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType="0", OrdStatus="0", ClOrdID=order().ClOrdID)

    with allure.step("3. Send Pending Execution Report"):
        getattr(report, state)(ExecID="exec-2")
        acceptor.send(report())
        message = initiator.wait_message(timeout=10, condition=lambda x: x[0].ClOrdID == order().ClOrdID)
        assert_fix_message(message[0], MsgType="8", ExecType=exec_type, OrdStatus=ord_status, ClOrdID=order().ClOrdID)
