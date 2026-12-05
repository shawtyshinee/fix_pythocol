import os
from dotenv import load_dotenv
from src import Acceptor, Initiator
import pytest
from pathlib import Path


load_dotenv()


@pytest.fixture(scope="session")
def fix_version() -> str:
    return os.getenv("FIX_VERSION")


@pytest.fixture(scope="session")
def fix_host() -> str:
    return os.getenv("FIX_HOST")


@pytest.fixture(scope="session")
def initiator_sender_id() -> str:
    return os.getenv("INITIATOR_SENDER_ID")


@pytest.fixture(scope="session")
def initiator_target_id() -> str:
    return os.getenv("INITIATOR_TARGET_ID")


@pytest.fixture(scope="session")
def acceptor_sender_id() -> str:
    return os.getenv("ACCEPTOR_SENDER_ID")


@pytest.fixture(scope="session")
def acceptor_target_id() -> str:
    return os.getenv("ACCEPTOR_TARGET_ID")


@pytest.fixture(scope="session")
def listen_port() -> int:
    return os.getenv("LISTEN_PORT")


@pytest.fixture(scope="session")
def file_store_path() -> str:
    return os.getenv("FILE_STORE_PATH")


@pytest.fixture(scope="session")
def file_log_path() -> str:
    return os.getenv("FILE_LOG_PATH")

import time

@pytest.fixture(scope="session")
def initiator(acceptor: Acceptor, fix_version: str, initiator_sender_id: str, initiator_target_id: str, 
              fix_host: str, listen_port: int, file_log_path: str, file_store_path: str) -> Initiator:
    
    print(
        f"fix version: {fix_version} | sender id: {initiator_sender_id} | target id: {initiator_target_id} \n| host: {fix_host} | listen port: {listen_port} \n log path {file_log_path} | store path {file_store_path}"
    )
    
    
    initiator = Initiator(
        fix_version=fix_version,
        sender_id=initiator_sender_id,
        target_id=initiator_target_id,
        port=listen_port,
        host=fix_host,
        ReconnectInterval=1,
        **{"FileStorePath": file_store_path, "FileLogPath": file_log_path}
    )
    try:
        initiator.start()
        yield initiator
    finally:
        initiator.stop()


@pytest.fixture(scope="session")
def acceptor(fix_version: str, acceptor_sender_id: str, acceptor_target_id: str,
             fix_host: str, listen_port: int, file_log_path: str, file_store_path: str) -> Acceptor:
    acceptor = Acceptor(
        fix_version=fix_version,
        sender_id=acceptor_sender_id,
        target_id=acceptor_target_id,
        port=listen_port,
        host=fix_host,
        ReconnectInterval=1,
        **{"FileStorePath": file_store_path, "FileLogPath": file_log_path}
    )
    try:
        # Initiator.start() waits for logon, so the listener must already be running.
        acceptor._acceptor.start()
        acceptor._application.run()
        yield acceptor
    finally:
        acceptor.stop()
