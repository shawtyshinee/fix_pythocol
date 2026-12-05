import allure
import random

from src.message import Message
from src.allure_reporting import attach_message



__all__ = [
    "build_default_fix_message"
]


def build_default_fix_message(symbol_name: str, quantity: int, price: float) -> Message:
    """Create a message with common limit-order fields.

    Args:
        symbol_name: Instrument symbol for tag 55.
        quantity: Number of lots to order.
        price: Limit price for tag 44.

    Returns:
        A mutable Message with Symbol, OrderQty, OrdType, and Price set.

    Raises:
        ValueError: If quantity, lot_size, or price is not positive.

    Add the message type, session, order ID, side, and other fields required
    by the counterparty before sending.
    """
    with allure.step("Build default order"):
        if quantity <= 0 or price <= 0:
            raise ValueError("Fields quantity, lot_size, price must be > 0")

        message = Message(
            Symbol=symbol_name, 
            Price=price, 
            OrderQty=quantity, 
            Side="1", 
            ClOrdID=f"order-{random.randint(1000, 999999)}", 
            OrdType="2"
        )
        attach_message(message, "Default Order")
        return message
