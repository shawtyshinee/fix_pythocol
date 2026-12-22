import allure
import random

from src.fix.message import Message
from src.utils import attach_message

__all__ = [
    "build_default_fix_message"
]


def build_default_fix_message(symbol_name: str, quantity: int, price: float) -> Message:
    with allure.step("Build default FIX message"):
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
        attach_message(message, "Default FIX message")
        return message
