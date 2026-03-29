"""
gui/styles.py
Complete dark theme stylesheet for the entire application.
"""

MAIN_STYLESHEET = """
/* ─── Global ──────────────────────────────────────────────────────────── */
QWidget {
    background-color: #0f172a;
    color: #f1f5f9;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
}
QMainWindow {
    background-color: #0f172a;
}

/* ─── Scroll Bars ─────────────────────────────────────────────────────── */
QScrollBar:vertical {
    background: #1e293b;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #475569;
    border-radius: 4px;
    min-height: 30px;
}
QScrollBar::handle:vertical:hover { background: #64748b; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal {
    background: #1e293b;
    height: 8px;
    border-radius: 4px;
}
QScrollBar::handle:horizontal {
    background: #475569;
    border-radius: 4px;
    min-width: 30px;
}
QScrollBar::handle:horizontal:hover { background: #64748b; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

/* ─── Buttons ─────────────────────────────────────────────────────────── */
QPushButton {
    background-color: #334155;
    color: #f1f5f9;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
    font-size: 13px;
}
QPushButton:hover { background-color: #475569; }
QPushButton:pressed { background-color: #1e293b; }
QPushButton:disabled { background-color: #1e293b; color: #475569; }

QPushButton#btnStart {
    background-color: #10b981;
    color: #fff;
    font-size: 14px;
    padding: 10px 28px;
    border-radius: 8px;
}
QPushButton#btnStart:hover { background-color: #059669; }
QPushButton#btnStart:pressed { background-color: #047857; }

QPushButton#btnStop {
    background-color: #ef4444;
    color: #fff;
    font-size: 14px;
    padding: 10px 28px;
    border-radius: 8px;
}
QPushButton#btnStop:hover { background-color: #dc2626; }
QPushButton#btnStop:pressed { background-color: #b91c1c; }

QPushButton#btnPause {
    background-color: #f59e0b;
    color: #1f2937;
    font-size: 13px;
    padding: 8px 20px;
    border-radius: 6px;
}
QPushButton#btnPause:hover { background-color: #d97706; }

QPushButton#btnRunOnce {
    background-color: #6366f1;
    color: #fff;
    font-size: 13px;
    padding: 8px 18px;
    border-radius: 6px;
}
QPushButton#btnRunOnce:hover { background-color: #4f46e5; }

QPushButton#btnSaveSettings {
    background-color: #6366f1;
    color: #fff;
    padding: 8px 20px;
    border-radius: 6px;
}
QPushButton#btnSaveSettings:hover { background-color: #4f46e5; }

QPushButton#btnClearLogs {
    background-color: #1e293b;
    color: #94a3b8;
    padding: 5px 12px;
    border-radius: 4px;
    font-size: 11px;
}
QPushButton#btnClearLogs:hover { background-color: #334155; color: #f1f5f9; }

QPushButton#btnOpenGithub {
    background-color: #1e293b;
    color: #818cf8;
    border: 1px solid #3730a3;
    padding: 4px 10px;
    border-radius: 4px;
    font-size: 11px;
}
QPushButton#btnOpenGithub:hover { background-color: #312e81; color: #fff; }

/* ─── Input Fields ────────────────────────────────────────────────────── */
QLineEdit, QTextEdit, QPlainTextEdit {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f1f5f9;
    selection-background-color: #4f46e5;
}
QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
    border: 1px solid #6366f1;
}
QLineEdit:read-only { background-color: #0f172a; color: #94a3b8; }

/* ─── Combo Box ───────────────────────────────────────────────────────── */
QComboBox {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f1f5f9;
    min-width: 120px;
}
QComboBox:hover { border-color: #6366f1; }
QComboBox::drop-down {
    border: none;
    width: 24px;
}
QComboBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 6px solid #94a3b8;
    margin-right: 6px;
}
QComboBox QAbstractItemView {
    background-color: #1e293b;
    border: 1px solid #334155;
    selection-background-color: #4f46e5;
    outline: none;
}

/* ─── Spin Box ────────────────────────────────────────────────────────── */
QSpinBox {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 6px 10px;
    color: #f1f5f9;
}
QSpinBox:focus { border-color: #6366f1; }
QSpinBox::up-button, QSpinBox::down-button {
    background-color: #334155;
    border: none;
    width: 18px;
}
QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #475569;
}

/* ─── Labels ──────────────────────────────────────────────────────────── */
QLabel { color: #f1f5f9; }
QLabel#labelTitle {
    font-size: 22px;
    font-weight: 800;
    color: #818cf8;
}
QLabel#labelSubtitle {
    font-size: 12px;
    color: #64748b;
}
QLabel#labelSectionTitle {
    font-size: 14px;
    font-weight: 700;
    color: #94a3b8;
    padding: 4px 0;
}
QLabel#labelStatus {
    font-size: 13px;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 12px;
}
QLabel#labelStatus[status="RUNNING"] {
    background-color: #064e3b;
    color: #34d399;
}
QLabel#labelStatus[status="STOPPED"] {
    background-color: #1e293b;
    color: #94a3b8;
}
QLabel#labelStatus[status="PAUSED"] {
    background-color: #451a03;
    color: #fbbf24;
}
QLabel#labelCountdown {
    font-size: 11px;
    color: #64748b;
}
QLabel#labelStatValue {
    font-size: 26px;
    font-weight: 800;
    color: #818cf8;
}
QLabel#labelStatLabel {
    font-size: 11px;
    color: #64748b;
    text-transform: uppercase;
}

/* ─── Group Box ───────────────────────────────────────────────────────── */
QGroupBox {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 8px;
    margin-top: 12px;
    padding: 12px;
    font-weight: 600;
    color: #94a3b8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    left: 12px;
    color: #94a3b8;
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 1px;
}

/* ─── Tab Widget ──────────────────────────────────────────────────────── */
QTabWidget::pane {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 8px;
    border-top-left-radius: 0;
}
QTabBar::tab {
    background-color: #0f172a;
    color: #64748b;
    padding: 10px 20px;
    border: 1px solid #334155;
    border-bottom: none;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: 600;
    min-width: 100px;
}
QTabBar::tab:selected {
    background-color: #1e293b;
    color: #f1f5f9;
    border-color: #334155;
}
QTabBar::tab:hover:!selected { background-color: #1e293b; color: #94a3b8; }

/* ─── Table Widget ────────────────────────────────────────────────────── */
QTableWidget {
    background-color: #1e293b;
    gridline-color: #334155;
    border: none;
    border-radius: 6px;
    selection-background-color: #312e81;
    alternate-background-color: #0f172a;
}
QTableWidget::item { padding: 8px; color: #f1f5f9; border: none; }
QTableWidget::item:selected { background-color: #312e81; color: #fff; }
QHeaderView::section {
    background-color: #0f172a;
    color: #64748b;
    padding: 8px;
    border: none;
    border-bottom: 1px solid #334155;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}
QHeaderView::section:first { border-top-left-radius: 6px; }

/* ─── Progress Bar ────────────────────────────────────────────────────── */
QProgressBar {
    background-color: #0f172a;
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6366f1, stop:1 #8b5cf6);
    border-radius: 4px;
}

/* ─── Check Box ───────────────────────────────────────────────────────── */
QCheckBox {
    color: #94a3b8;
    spacing: 8px;
}
QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border: 1px solid #475569;
    border-radius: 3px;
    background-color: #1e293b;
}
QCheckBox::indicator:checked {
    background-color: #6366f1;
    border-color: #6366f1;
}
QCheckBox:hover { color: #f1f5f9; }

/* ─── Splitter ────────────────────────────────────────────────────────── */
QSplitter::handle { background-color: #334155; }
QSplitter::handle:horizontal { width: 2px; }
QSplitter::handle:vertical { height: 2px; }
QSplitter::handle:hover { background-color: #6366f1; }

/* ─── Status Bar ──────────────────────────────────────────────────────── */
QStatusBar {
    background-color: #1e293b;
    color: #64748b;
    border-top: 1px solid #334155;
    font-size: 11px;
}
QStatusBar::item { border: none; }

/* ─── Tool Tip ────────────────────────────────────────────────────────── */
QToolTip {
    background-color: #334155;
    color: #f1f5f9;
    border: 1px solid #475569;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}

/* ─── Separator ───────────────────────────────────────────────────────── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {
    color: #334155;
    background-color: #334155;
    max-height: 1px;
}

/* ─── Log Text ────────────────────────────────────────────────────────── */
QPlainTextEdit#logWidget {
    background-color: #0a0f1a;
    color: #94a3b8;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
    border: 1px solid #1e293b;
    border-radius: 6px;
    padding: 8px;
    selection-background-color: #4f46e5;
}

/* ─── Agent Status Indicators ─────────────────────────────────────────── */
QLabel#agentIdle   { color: #64748b; }
QLabel#agentRun    { color: #fbbf24; }
QLabel#agentOk     { color: #34d399; }
QLabel#agentError  { color: #f87171; }
"""
