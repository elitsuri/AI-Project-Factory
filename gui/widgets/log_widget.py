"""
gui/widgets/log_widget.py
Real-time color-coded log viewer with filtering and auto-scroll.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit,
    QPushButton, QComboBox, QLabel
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QColor, QTextCharFormat, QTextCursor, QFont
from utils.logger import LogEntry, LogLevel


LOG_COLORS = {
    LogLevel.DEBUG:   "#475569",
    LogLevel.INFO:    "#94a3b8",
    LogLevel.SUCCESS: "#34d399",
    LogLevel.WARNING: "#fbbf24",
    LogLevel.ERROR:   "#f87171",
}

LOG_BG = {
    LogLevel.ERROR:   "#1a0000",
    LogLevel.SUCCESS: "#001a0d",
    LogLevel.WARNING: "#1a1200",
}


class LogWidget(QWidget):
    """Real-time log viewer with color coding and filtering."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pending_entries: list[LogEntry] = []
        self._filter_level = "ALL"
        self._auto_scroll = True
        self._max_lines = 2000
        self._setup()
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._flush)
        self._timer.start(100)  # Flush every 100ms for smooth GUI

    def _setup(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        # Toolbar
        toolbar = QWidget()
        toolbar.setStyleSheet("background: #1e293b; border-radius: 6px; padding: 2px;")
        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(8, 4, 8, 4)
        tb_layout.setSpacing(8)

        lbl = QLabel("LOGS")
        lbl.setStyleSheet("font-size: 11px; font-weight: 700; color: #64748b; letter-spacing: 1px;")

        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["ALL", "INFO", "SUCCESS", "WARNING", "ERROR"])
        self.filter_combo.setFixedWidth(110)
        self.filter_combo.currentTextChanged.connect(self._on_filter_changed)

        self.auto_scroll_btn = QPushButton("⬇ Auto-scroll")
        self.auto_scroll_btn.setCheckable(True)
        self.auto_scroll_btn.setChecked(True)
        self.auto_scroll_btn.setObjectName("btnClearLogs")
        self.auto_scroll_btn.setFixedWidth(100)
        self.auto_scroll_btn.toggled.connect(lambda v: setattr(self, "_auto_scroll", v))

        self.clear_btn = QPushButton("🗑 Clear")
        self.clear_btn.setObjectName("btnClearLogs")
        self.clear_btn.setFixedWidth(70)
        self.clear_btn.clicked.connect(self.clear)

        tb_layout.addWidget(lbl)
        tb_layout.addWidget(QLabel("Filter:"))
        tb_layout.addWidget(self.filter_combo)
        tb_layout.addStretch()
        tb_layout.addWidget(self.auto_scroll_btn)
        tb_layout.addWidget(self.clear_btn)

        # Log text area
        self.text_edit = QPlainTextEdit()
        self.text_edit.setObjectName("logWidget")
        self.text_edit.setReadOnly(True)
        self.text_edit.setMaximumBlockCount(self._max_lines)
        font = QFont("Consolas", 11)
        font.setStyleHint(QFont.StyleHint.Monospace)
        self.text_edit.setFont(font)

        layout.addWidget(toolbar)
        layout.addWidget(self.text_edit)

    def append_entry(self, entry: LogEntry):
        """Thread-safe: queue entry for rendering."""
        self._pending_entries.append(entry)

    def _flush(self):
        """Called from main thread timer to render queued entries."""
        if not self._pending_entries:
            return
        entries = self._pending_entries[:]
        self._pending_entries.clear()

        cursor = self.text_edit.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)

        for entry in entries:
            if self._filter_level != "ALL" and entry.level != self._filter_level:
                continue
            self._insert_entry(cursor, entry)

        if self._auto_scroll:
            self.text_edit.moveCursor(QTextCursor.MoveOperation.End)
            self.text_edit.ensureCursorVisible()

    def _insert_entry(self, cursor: QTextCursor, entry: LogEntry):
        """Insert a colored log entry into the text edit."""
        fmt = QTextCharFormat()
        color = LOG_COLORS.get(entry.level, "#94a3b8")
        fmt.setForeground(QColor(color))
        if entry.level in LOG_BG:
            fmt.setBackground(QColor(LOG_BG[entry.level]))

        cursor.insertText(entry.formatted() + "\n", fmt)

    def _on_filter_changed(self, level: str):
        self._filter_level = level

    def clear(self):
        self.text_edit.clear()
        self._pending_entries.clear()

    def load_history(self, entries: list[LogEntry]):
        """Load existing log history on startup."""
        for entry in entries[-500:]:
            self._pending_entries.append(entry)
