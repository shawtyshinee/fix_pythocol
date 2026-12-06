# FIX Pythocol

```text
~~MADE~~ THB, ENHANCED WITH CODEX' HELP :)
```

FIX Pythocol is a **Linux-only** Python wrapper around [QuickFIX](https://www.quickfixengine.org/) for FIX socket sessions, mutable messages, response rules, and order and execution-report builders. The project is used from a checkout; its import package is `src`.

## Architecture

`Initiator` and `Acceptor` configure QuickFIX session settings, a file store, and a file log using `src/fix.default.cfg` and the bundled XML dictionaries. QuickFIX invokes `Application` callbacks, which convert incoming messages to `Message` objects and put application and administrative messages in separate queues. Application messages are also dispatched to the first matching rule, or to the default response if none matches. Outgoing domain messages are converted to QuickFIX messages and sent to the session. Builder contexts mutate a `Message` with request or execution-report fields; they do not guarantee a complete counterparty-valid message.

## Prerequisites and installation

- **Linux only** is the supported runtime environment.
- Python 3.10 or newer is required by the type annotation syntax. The repository does not declare a tested Python version range.
- QuickFIX has a native extension. A C++ compiler, Python development headers, and standard build tools may be needed when a compatible wheel is unavailable. For example, on Debian/Ubuntu:

```bash
sudo apt-get update
sudo apt-get install build-essential python3-dev python3-venv
```

From the repository root, create an environment and install the pinned dependencies:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The requirements include QuickFIX, Allure, pytest, and python-dotenv. There is no package installation manifest; run Python from the checkout root.

## Configuration

The library does not load `.env` or read environment variables itself. Its test fixtures call `load_dotenv()` and pass these values to the session constructors. To run the example tests, copy and populate the template:

```bash
cp .env.example .env
```

```env
FIX_VERSION=FIX.4.4
FIX_HOST=127.0.0.1
LISTEN_PORT=9876
INITIATOR_SENDER_ID=CLIENT
INITIATOR_TARGET_ID=SERVER
ACCEPTOR_SENDER_ID=SERVER
ACCEPTOR_TARGET_ID=CLIENT
FILE_STORE_PATH=./FixPythocolSession
FILE_LOG_PATH=./FixPythocolLogs
```

All values are optional for library imports and direct use, but the supplied test fixtures need usable values for all of them. The template leaves them empty; `os.getenv` returns `None` when absent. The fixtures pass `LISTEN_PORT` as a string. Corresponding sender and target IDs must be reversed across the two endpoints.

| Variable | Required by example fixtures | Default | Purpose |
| --- | --- | --- | --- |
| `FIX_VERSION` | Yes | None | Session BeginString, e.g. `FIX.4.4`. |
| `FIX_HOST` | Yes | None | Initiator connection host; also passed as an acceptor setting. |
| `LISTEN_PORT` | Yes | None | Acceptor port and initiator connection port. |
| `INITIATOR_SENDER_ID` | Yes | None | Initiator SenderCompID. |
| `INITIATOR_TARGET_ID` | Yes | None | Initiator TargetCompID. |
| `ACCEPTOR_SENDER_ID` | Yes | None | Acceptor SenderCompID. |
| `ACCEPTOR_TARGET_ID` | Yes | None | Acceptor TargetCompID. |
| `FILE_STORE_PATH` | Yes | None | QuickFIX file store path passed to both sessions. |
| `FILE_LOG_PATH` | Yes | None | QuickFIX log path passed to both sessions. |

For direct use, pass QuickFIX settings as constructor keyword arguments, for example `FileStorePath`, `FileLogPath`, or `HeartBtInt`. The defaults in `src/fix.default.cfg` include `./FixPythocolSession/`, `./FixPythocolLogs`, a one-second heartbeat, `NonStopSession=Y`, and `ResetOnLogon=Y`. Paths are relative to the working directory. The acceptor writes a temporary settings file in the `src` directory when constructed, so that directory must be writable.

## Usage

For normal use, run the acceptor and initiator as separate processes. Start the acceptor first; its `start()` method listens and waits for the initiator to log on. For example, run this acceptor script:

```python
from src import Acceptor, ExecutionReportContext, Message

acceptor = Acceptor("FIX.4.4", "SERVER", "CLIENT", 9876)
try:
    acceptor.start()
    order = acceptor.wait_message(timeout=10)[0]
    report = ExecutionReportContext(Message(
        Symbol=order.Symbol, ClOrdID=order.ClOrdID,
        OrderQty=order.OrderQty, Side=order.Side,
        OrderID="order-1", ExecID="exec-1",
    )).new()
    acceptor.send(report())
finally:
    acceptor.stop()
```

Then run the initiator script in another process while the acceptor is waiting:

```python
from src import Initiator, OrderContext, build_default_fix_message

initiator = Initiator("FIX.4.4", "CLIENT", "SERVER", 9876, host="127.0.0.1")
try:
    initiator.start()
    order = OrderContext(build_default_fix_message("AAPL", quantity=10, price=55.1)).new()
    initiator.send(order())
    report = initiator.wait_message(timeout=10, condition=lambda messages: messages[0].ClOrdID == order().ClOrdID)[0]
    print(report.OrdStatus)
finally:
    initiator.stop()
```

The acceptor waits approximately five seconds for logon, so start the initiator promptly. Configure the same host, port, FIX version, and reversed sender and target IDs on both sides.

The tests demonstrate both endpoints in one process. Their fixture uses the private `_acceptor` and `_application` attributes only to show how the library works with both endpoints in the example: it starts the listener and application worker before starting the initiator, since `Acceptor.start()` waits for logon before returning. This fixture-style sequence does not start the acceptor's readable log follower. Stop both sessions after use:

```python
from src import Acceptor, Initiator, Message, OrderContext, ExecutionReportContext, build_default_fix_message

acceptor = Acceptor("FIX.4.4", "SERVER", "CLIENT", 9876)
initiator = Initiator("FIX.4.4", "CLIENT", "SERVER", 9876, host="127.0.0.1")
try:
    acceptor._acceptor.start()
    acceptor._application.run()
    initiator.start()

    order = OrderContext(build_default_fix_message("AAPL", quantity=10, price=55.1)).new()
    initiator.send(order())
    received_order = acceptor.wait_message(timeout=10, condition=lambda messages: messages[0].ClOrdID == order().ClOrdID)[0]

    report = ExecutionReportContext(Message(
        Symbol=received_order.Symbol, ClOrdID=received_order.ClOrdID,
        OrderQty=received_order.OrderQty, Side=received_order.Side,
        OrderID="order-1", ExecID="exec-1",
    )).new()
    acceptor.send(report())
    received_report = initiator.wait_message(timeout=10, condition=lambda messages: messages[0].ClOrdID == order().ClOrdID)[0]
    print(received_report.OrdStatus)
finally:
    initiator.stop()
    acceptor.stop()
```

### Multithreading launch

To run both endpoints in one process using the public API, start the acceptor in a thread: `acceptor.start()` waits for the initiator to log on. Start the initiator promptly, then join the acceptor thread before exchanging messages.

```python
from concurrent.futures import ThreadPoolExecutor
from src import Acceptor, Initiator, Message, OrderContext, ExecutionReportContext, build_default_fix_message

acceptor = Acceptor("FIX.4.4", "SERVER", "CLIENT", 9876)
initiator = Initiator("FIX.4.4", "CLIENT", "SERVER", 9876, host="127.0.0.1")

try:
    with ThreadPoolExecutor(max_workers=1) as executor:
        acceptor_start = executor.submit(acceptor.start)
        initiator.start()
        acceptor_start.result()

    order = OrderContext(build_default_fix_message("AAPL", quantity=10, price=55.1)).new()
    initiator.send(order())
    received_order = acceptor.wait_message(timeout=10, condition=lambda messages: messages[0].ClOrdID == order().ClOrdID)[0]

    report = ExecutionReportContext(Message(
        Symbol=received_order.Symbol, ClOrdID=received_order.ClOrdID,
        OrderQty=received_order.OrderQty, Side=received_order.Side,
        OrderID="order-1", ExecID="exec-1",
    )).new()
    acceptor.send(report())
    received_report = initiator.wait_message(timeout=10, condition=lambda messages: messages[0].ClOrdID == order().ClOrdID)[0]
    print(received_report.OrdStatus)
finally:
    initiator.stop()
    acceptor.stop()
```

Actual counterparties may require additional fields and stricter validation. For mapping-built messages, both session wrappers fill missing tags 8, 49, 56, and 60 on send; raw-string messages are sent as supplied. `Application.send`, including inside a rule, does not add these fields.

```python
from src import Message, OrderContext, ExecutionReportContext, build_default_fix_message

order = OrderContext(build_default_fix_message("AAPL", quantity=2, price=150.0)).new()()
report = ExecutionReportContext(Message({8: "FIX.4.4", 11: "order-1"})).fulfill({14: "2", 32: "2", 31: "150"})()
print(order.model_dump(use_tag_id=True))
print(report.get(39))
```

## API reference

Signatures below reproduce source annotations; parameters without annotations are untyped. `t` means `typing`, and `fix` means `quickfix`. Unless noted, methods return `None`; QuickFIX, conversion, file, and network errors can also propagate.

### Sessions

```python
Initiator(fix_version: t.Literal['FIX.4.4', 'FIX.5.0', 'FIXT.1.1', 'FIX.4.2'], sender_id: str, target_id: str, port: int, host: str = '0.0.0.0', **config)
Acceptor(fix_version: t.Literal['FIX.4.4', 'FIX.5.0', 'FIXT.1.1', 'FIX.4.2'], sender_id: str, target_id: str, port: int, **config)
```

`fix_version` selects BeginString and XML dictionary; IDs identify the local and remote endpoints; `port` is the socket port; `host` is the initiator connection host; `config` supplies QuickFIX settings. These literal annotations are not runtime validation, and bundled dictionaries and constructor annotations do not guarantee every version works. In particular, mapping conversion for `FIXT.1.1` contains a `dict.git` typo and can raise `AttributeError`. `FIX.4.4` is the example configuration.

| Method | Description and result |
| --- | --- |
| `start(self) -> None` | Start QuickFIX and wait up to approximately five seconds for logon; raises `SocketConnectionError` on timeout. Acceptor also starts its worker after logon. |
| `stop(self) -> None` | Stop the session and readable log follower; acceptor also signals its worker. |
| `send(self, message: Message) -> None` | Send a message, adding missing session fields and UTC tag 60 for non-raw messages. |
| `wait_message(self, message_count: int = 1, timeout: int = 5, condition: t.Callable[[t.List[Message]], bool] = None) -> t.List[Message]` | Poll the application queue for a batch; raise `MessageNotFound` on timeout. |
| `Initiator.wait_admin_message(self, message_count: int = 1, timeout: int = 5, condition: t.Callable[[t.List[Message]], bool] = None) -> t.List[Message]` | Same behavior for administrative messages. |
| `Acceptor.add_rule(self, condition: t.Callable[[Message], bool], scenario: t.Callable[[Application, Message], None]) -> None` | Register a predicate and callback. First matching rule wins. |
| `Acceptor.add_default_response(self, message: Message) -> None` | Set the response used when no rule matches. |

Waits poll at roughly 0.3-second intervals. A batch is removed before its condition is evaluated; a rejected batch is discarded. Queues insert newest messages first, and the current multi-message pop implementation can skip entries or raise `IndexError`; use single-message waits when order matters.

### Message

```python
Message(tag_map: t.MutableMapping = None, from_string: str = None, **tags)
```

`tag_map` maps numeric IDs or `FixTags` names to values; `tags` supplies named fields (numeric IDs can be written as `_35`). `from_string` accepts a SOH-delimited FIX string ending in SOH. It takes precedence over `tag_map`. Unknown numeric tags are supported; unknown named tags raise `KeyError`. Malformed raw fields can raise `ValueError`. A `party_value` list of mappings is stored separately; supplying it in a mapping removes that key from the caller's mapping. Raw party parsing assumes tag 453 followed by three fields per party.

| Method | Description and result |
| --- | --- |
| `is_string(self) -> bool` | Whether the message still represents an unmodified raw string. |
| `get(self, tag: int \| str) -> str \| None` | Look up an ID or field name; returns the original value, which may not be a string. |
| `update(self, tag_map: t.MutableMapping = None, from_string: str = None, **tags) -> None` | Apply fields and mark the message as non-raw. |
| `pop(self, tag: int \| str) -> str` | Remove and return a field, or the party list for `party_value`; missing fields raise `KeyError`. Actual values can have other types. |
| `model_dump(self, use_tag_id: bool = False) -> t.MutableMapping` | Return fields keyed by names or numeric IDs. The numeric form is the internal mapping. |
| `model_dump_parties(self, use_tag_id: bool = False) -> t.List` | Return separately stored party fields by name or ID. Raw parsed parties have a different internal representation and may not support the named form. |
| `__str__(self) -> str` / `__repr__(self) -> str` | Render readable lines / SOH-delimited numeric fields. Raw messages retain their original text until updated. |

`FixTags` is an `IntEnum` of tag names and IDs. `SOH` is the delimiter character. `calculate_checksum(message: str) -> str` sums character code points modulo 256 and returns a three-digit string; pass the exact content to checksum.

### Builders

```python
build_default_fix_message(symbol_name: str, quantity: int, price: float) -> Message
OrderContext(message: Message)
ExecutionReportContext(message: Message)
```

The default builder sets Symbol, OrderQty, Price, Side `1`, a random `ClOrdID`, and OrdType `2`; it raises `ValueError` for nonpositive quantity or price. It does not set MsgType. Context constructors raise `TypeError` unless `message` is a `Message`. Calling `context() -> Message` returns the same wrapped object.

| Method signature | Effect |
| --- | --- |
| `OrderContext.new(self, fields=None, **tags) -> Message` | Apply fields and set MsgType `D`. |
| `OrderContext.cancel(self, fields=None, **tags) -> Message` | Apply fields and set MsgType `F`. |
| `ExecutionReportContext.new(self, fields=None, **tags) -> Message` | Set execution report status `0`. |
| `ExecutionReportContext.fulfill(self, fields=None, **tags) -> Message` | Set filled status `2`; `fullfil` is an alias. |
| `ExecutionReportContext.partfill(self, fields=None, **tags) -> Message` | Set partial fill status `1`; `partial_fill` is an alias. |
| `ExecutionReportContext.cancel(self, fields=None, **tags) -> Message` | Set canceled status `4`. |
| `ExecutionReportContext.reject(self, fields=None, **tags) -> Message` | Set rejected status `8`. |
| `ExecutionReportContext.pending_new(self, fields=None, **tags) -> Message` | Set pending-new status `A`. |
| `ExecutionReportContext.pending_cancel(self, fields=None, **tags) -> Message` | Set pending-cancel status `6`. |
| `ExecutionReportContext.pending_replace(self, fields=None, **tags) -> Message` | Set pending-replace status `E`; raises `ValueError` for FIX 4.0/4.1. |

Despite their `-> Message` annotations, concrete state methods return the context for chaining. `fields` is an optional mapping and `tags` supplies named fields. They mutate the wrapped message, remove fields inappropriate to the chosen state/version, and add some defaults. Tag 8 chooses version, defaulting to FIX 4.4. FIX 4.0–4.2 use legacy fill ExecType values; later versions use `F`. FIX 4.0 omits ExecType. Use separate messages for independent reports.

`IOrderContext` and `IExecutionReportContext` are exported from `src`; their constructors, `__call__`, and state signatures match the corresponding contexts above. Their state methods raise `NotImplementedError`; subclasses can use `_update(self, fields=None, **tags)` to apply fields. Define aliases in a subclass if needed.

### Application and utilities

```python
Application(fix_version: t.Literal['FIX.4.4', 'FIX.5.0', 'FIXT.1.1', 'FIX.4.2'])
```

This QuickFIX callback bridge is normally managed by a session wrapper. Its public methods are:

| Signature | Effect |
| --- | --- |
| `get_session(self) -> fix.SessionID` | Return the session ID assigned by `onCreate` (initially `None`). |
| `pop_received_message(self, count: int = 1) -> t.List[Message]` | Remove application messages; raises `MessageNotFound` if too few. |
| `pop_received_admin_message(self, count: int = 1) -> t.List[Message]` | Remove administrative messages; same error. |
| `clear_messages_stack(self) -> None` | Clear application messages. |
| `add_rule_scenario(self, key: t.Callable, value: t.Callable) -> None` | Register predicate and callback. |
| `remove_rule_scenario(self, key: t.Callable) -> t.Callable` | Remove and return callback; raises `KeyError` if absent. |
| `clear_all_rule_scenario(self) -> None` | Clear rules. |
| `add_default_response(self, message: Message) -> None` / `clear_default_response(self) -> None` | Set / clear fallback response. |
| `send(self, message: Message) -> None` | Convert and send through the active QuickFIX session. |
| `run(self) -> None` / `stop(self) -> None` | Start a worker / signal it to stop. |
| `onCreate(self, session_id: fix.SessionID) -> None` | Store session ID. |
| `onLogon(self, session_id: fix.SessionID) -> None` / `onLogout(self, session_id: fix.SessionID) -> None` | QuickFIX lifecycle callbacks; no additional action. |
| `toAdmin(self, message: fix.Message, session_id: fix.SessionID) -> None` / `toApp(self, message: fix.Message, session_id: fix.SessionID) -> None` | Outbound callbacks; no additional action. |
| `fromAdmin(self, message: fix.Message, session_id: fix.SessionID) -> None` / `fromApp(self, message: fix.Message, session_id: fix.SessionID) -> None` | Queue inbound messages; `fromApp` also runs rules or fallback. |

`SocketConnectionError` and `MessageNotFound` are public exception classes. `src.allure_reporting.attach_message(message: Message, name: str) -> None` and `attach_messages(messages: list[Message], name: str) -> None` attach text representations to Allure. `src.utils.generate_tags.generate_fix_tags() -> None` downloads the upstream FIX 5.0 SP2 dictionary and writes `fix_tags.py` in the current directory; network, parsing, and file errors propagate, and duplicate names or missing fields raise `ValueError`.

## Logging and reports

QuickFIX writes session and raw message logs under `FileLogPath`. Each wrapper's `start()` method starts a background follower that appends newly written complete entries to `READABLE.<BeginString>-<SenderCompID>-<TargetCompID>.messages.log` in that directory. The fixture-style acceptor startup above bypasses that follower. It starts at the existing raw file's end, follows rotation/truncation, preserves timestamps, and determines direction from tags 49 and 56. Formatter failures are emitted through Python's `logging` module under `src.fix_log_formatter`; the library does not configure handlers or levels. There are no logging environment flags. Configure Python logging in the calling application if desired.

```bash
python -m src.fix_log_formatter --initiator CLIENT --acceptor SERVER FixPythocolLogs/FIX.4.4-CLIENT-SERVER.messages.current.log
```

The CLI reads stdin if the file is omitted or `-`, writes formatted lines to stdout, and reports the first invalid entry or file error to stderr with exit status 1. `format_log_entry(line: str, initiator_id: str, acceptor_id: str) -> str` formats one line and raises `ValueError` for invalid fields, timestamps, or endpoint IDs. `SessionLogFormatter(log_dir, session_name, initiator_id, acceptor_id)` exposes untyped `start(self)` and `stop(self)` methods. `main(argv=None) -> int` implements the CLI; argument parsing can raise `SystemExit`.

Session and builder operations also create Allure steps and text attachments when an Allure listener is active. Logs and attachments can contain credentials or trading data; protect them accordingly.

## Tests

After configuring `.env`, run the real local FIX session examples:

```bash
python -m pytest tests
python -m pytest tests --alluredir=allure-results
```

Install the [Allure CLI](https://allurereport.org/docs/install/) separately and run `allure serve allure-results` to view a report. Use a fresh results directory for a new run.
