# """Convert QuickFIX message log entries to a readable, directional format.

# Run with ``python -m src.fix_log_formatter --help`` for command-line usage.
# """

# import argparse
# import logging
# from pathlib import Path
# import re
# import sys
# import threading


# _TIMESTAMP = re.compile(r"^\d{8}-\d{2}:\d{2}:\d{2}(?:\.\d+)?$")
# _logger = logging.getLogger(__name__)


# class SessionLogFormatter:
#     """Follow a QuickFIX session log and append readable entries in the background."""

#     def __init__(self, log_dir, session_name, initiator_id, acceptor_id):
#         directory = Path(log_dir)
#         self.source = directory / f"{session_name}.messages.current.log"
#         self.destination = directory / f"READABLE.{session_name}.messages.log"
#         self.initiator_id = initiator_id
#         self.acceptor_id = acceptor_id
#         self._stop = threading.Event()
#         self._thread = None

#     def start(self):
#         if self._thread and self._thread.is_alive():
#             return
#         self._stop.clear()
#         try:
#             initial = self.source.stat()
#             identity, offset = (initial.st_dev, initial.st_ino), initial.st_size
#         except FileNotFoundError:
#             identity, offset = None, 0
#         self._thread = threading.Thread(target=self._follow, args=(identity, offset), daemon=True)
#         self._thread.start()

#     def stop(self):
#         self._stop.set()
#         if self._thread:
#             self._thread.join()
#             self._thread = None

#     def _follow(self, identity, offset):
#         def drain():
#             nonlocal identity, offset
#             try:
#                 with self.source.open("rb") as source:
#                     stat = self.source.stat()
#                     current = (stat.st_dev, stat.st_ino)
#                     if current != identity or stat.st_size < offset:
#                         identity, offset = current, 0
#                     source.seek(offset)
#                     while True:
#                         line = source.readline()
#                         if not line.endswith(b"\n"):
#                             break
#                         offset = source.tell()
#                         try:
#                             formatted = format_log_entry(line.decode("utf-8"), self.initiator_id, self.acceptor_id)
#                         except (ValueError, UnicodeError) as exc:
#                             _logger.warning("Cannot format FIX log entry in %s: %s", self.source, exc)
#                             continue
#                         with self.destination.open("a", encoding="utf-8") as output:
#                             output.write(formatted + "\n")
#             except FileNotFoundError:
#                 return
#             except OSError:
#                 _logger.exception("Cannot follow FIX message log %s", self.source)

#         while not self._stop.is_set():
#             drain()
#             self._stop.wait(0.1)
#         drain()


# def format_log_entry(line: str, initiator_id: str, acceptor_id: str) -> str:
#     """Format one QuickFIX message log line, preserving its timestamp and fields.

#     The two IDs must identify distinct session endpoints. An invalid line or
#     a message belonging to another session raises ``ValueError``.
#     """
#     if not initiator_id or not acceptor_id or initiator_id == acceptor_id:
#         raise ValueError("initiator and acceptor IDs must be nonempty and distinct")
#     timestamp, separator, payload = line.rstrip("\r\n").partition(" : ")
#     if not separator or not _TIMESTAMP.fullmatch(timestamp):
#         raise ValueError("expected a QuickFIX timestamp followed by ' : '")

#     raw_fields = payload.split("\x01")
#     if raw_fields[-1] == "":
#         raw_fields.pop()
#     fields = []
#     endpoints = {}
#     for field in raw_fields:
#         tag, separator, value = field.partition("=")
#         if not separator or not tag.isascii() or not tag.isdigit() or not value:
#             raise ValueError(f"invalid FIX field: {field!r}")
#         if tag in ("49", "56"):
#             if tag in endpoints:
#                 raise ValueError(f"duplicate session endpoint tag {tag}")
#             endpoints[tag] = value
#         fields.append(f"{tag} = {value}")

#     sender, target = endpoints.get("49"), endpoints.get("56")
#     if (sender, target) == (initiator_id, acceptor_id):
#         direction = "Initiator -> Acceptor"
#     elif (sender, target) == (acceptor_id, initiator_id):
#         direction = "Acceptor -> Initiator"
#     else:
#         raise ValueError("sender and target do not match the configured session IDs")
#     return f"{timestamp} : {direction} : {{ {'; '.join(fields)} }}"


# def main(argv=None) -> int:
#     parser = argparse.ArgumentParser(description=__doc__)
#     parser.add_argument("--initiator", required=True, help="initiator SenderCompID")
#     parser.add_argument("--acceptor", required=True, help="acceptor SenderCompID")
#     parser.add_argument("logfile", nargs="?", default="-", help="QuickFIX message log (default: stdin)")
#     args = parser.parse_args(argv)

#     try:
#         if args.logfile == "-":
#             lines = sys.stdin
#         else:
#             lines = open(args.logfile, encoding="utf-8", newline="")
#         try:
#             for line_number, line in enumerate(lines, 1):
#                 try:
#                     print(format_log_entry(line, args.initiator, args.acceptor))
#                 except ValueError as exc:
#                     print(f"{args.logfile}:{line_number}: {exc}", file=sys.stderr)
#                     return 1
#         finally:
#             if lines is not sys.stdin:
#                 lines.close()
#     except OSError as exc:
#         print(f"{args.logfile}: {exc}", file=sys.stderr)
#         return 1
#     return 0


# if __name__ == "__main__":
#     raise SystemExit(main())
