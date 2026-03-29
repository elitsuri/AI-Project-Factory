"""
utils/logger.py
Thread-safe logger that emits Qt signals for GUI integration.
"""
import logging
import threading
from datetime import datetime
from typing import Callable, Optional


class LogLevel:
    DEBUG = "DEBUG"
    INFO = "INFO"
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    ERROR = "ERROR"


class LogEntry:
    def __init__(self, level: str, message: str, source: str = "SYSTEM"):
        self.timestamp = datetime.now()
        self.level = level
        self.message = message
        self.source = source

    def formatted(self) -> str:
        ts = self.timestamp.strftime("%H:%M:%S")
        return f"[{ts}] [{self.source}] [{self.level}] {self.message}"


class AppLogger:
    """Central logger; callbacks receive LogEntry objects."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
                cls._instance._init()
        return cls._instance

    def _init(self):
        self._callbacks: list[Callable[[LogEntry], None]] = []
        self._history: list[LogEntry] = []
        self._max_history = 2000
        # Standard Python logger for file/console
        self._py_logger = logging.getLogger("AIFactory")
        if not self._py_logger.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(
                logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
            )
            self._py_logger.addHandler(handler)
            self._py_logger.setLevel(logging.DEBUG)

    def add_callback(self, cb: Callable[[LogEntry], None]):
        self._callbacks.append(cb)

    def remove_callback(self, cb: Callable[[LogEntry], None]):
        if cb in self._callbacks:
            self._callbacks.remove(cb)

    def _emit(self, entry: LogEntry):
        with self._lock:
            self._history.append(entry)
            if len(self._history) > self._max_history:
                self._history = self._history[-self._max_history:]
        for cb in list(self._callbacks):
            try:
                cb(entry)
            except Exception:
                pass

    def debug(self, msg: str, source: str = "SYSTEM"):
        entry = LogEntry(LogLevel.DEBUG, msg, source)
        self._py_logger.debug(f"[{source}] {msg}")
        self._emit(entry)

    def info(self, msg: str, source: str = "SYSTEM"):
        entry = LogEntry(LogLevel.INFO, msg, source)
        self._py_logger.info(f"[{source}] {msg}")
        self._emit(entry)

    def success(self, msg: str, source: str = "SYSTEM"):
        entry = LogEntry(LogLevel.SUCCESS, msg, source)
        self._py_logger.info(f"[{source}] ✓ {msg}")
        self._emit(entry)

    def warning(self, msg: str, source: str = "SYSTEM"):
        entry = LogEntry(LogLevel.WARNING, msg, source)
        self._py_logger.warning(f"[{source}] {msg}")
        self._emit(entry)

    def error(self, msg: str, source: str = "SYSTEM"):
        entry = LogEntry(LogLevel.ERROR, msg, source)
        self._py_logger.error(f"[{source}] {msg}")
        self._emit(entry)

    def get_history(self) -> list[LogEntry]:
        with self._lock:
            return list(self._history)


logger = AppLogger()
