__all__ = [
    "SocketConnectionError",
    "MessageNotFound",
    "InitiatorStartOrStopError",
    "AcceptorStartOrStopError"
]

class SocketConnectionError(Exception):
    pass

class MessageNotFound(Exception):
    pass

class InitiatorStartOrStopError(Exception):
    pass

class AcceptorStartOrStopError(Exception):
    pass
