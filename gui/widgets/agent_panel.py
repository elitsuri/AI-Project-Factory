"""
gui/widgets/agent_panel.py
Displays real-time status of all pipeline agents.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor


AGENT_ICONS = {
    "IdeaAgent":        "💡",
    "PromptAgent":      "📝",
    "CodeAgent":        "⚙️",
    "EnhancementAgent": "✨",
    "ProjectAgent":     "📁",
    "GitHubAgent":      "🐙",
}

STATUS_COLORS = {
    "IDLE":    ("#64748b", "●"),
    "RUNNING": ("#fbbf24", "◉"),
    "SUCCESS": ("#34d399", "✓"),
    "ERROR":   ("#f87171", "✗"),
}


class AgentRow(QWidget):
    """Single agent status row."""

    def __init__(self, agent_name: str, parent=None):
        super().__init__(parent)
        self.agent_name = agent_name
        self._setup()

    def _setup(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(10)

        icon = AGENT_ICONS.get(self.agent_name, "🔧")
        icon_lbl = QLabel(icon)
        icon_lbl.setFixedWidth(22)
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.name_lbl = QLabel(self.agent_name.replace("Agent", ""))
        self.name_lbl.setFixedWidth(110)

        self.status_icon = QLabel("●")
        self.status_icon.setFixedWidth(16)
        self.status_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.status_text = QLabel("IDLE")
        self.status_text.setFixedWidth(70)

        self.run_count_lbl = QLabel("0 runs")
        self.run_count_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        layout.addWidget(icon_lbl)
        layout.addWidget(self.name_lbl)
        layout.addWidget(self.status_icon)
        layout.addWidget(self.status_text)
        layout.addStretch()
        layout.addWidget(self.run_count_lbl)

        self._apply_status("IDLE")

    def update_status(self, status: str, run_count: int = 0, success_count: int = 0):
        self._apply_status(status)
        self.run_count_lbl.setText(f"{success_count}/{run_count}")

    def _apply_status(self, status: str):
        color, icon = STATUS_COLORS.get(status, ("#64748b", "●"))
        self.status_icon.setText(icon)
        self.status_icon.setStyleSheet(f"color: {color}; font-size: 14px;")
        self.status_text.setText(status)
        self.status_text.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: 700;")


class AgentPanel(QWidget):
    """Panel showing status of all agents."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rows: dict[str, AgentRow] = {}
        self._setup()

    def _setup(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        header = QLabel("AGENTS")
        header.setObjectName("labelSectionTitle")
        header.setStyleSheet("font-size: 11px; font-weight: 700; color: #64748b; "
                              "letter-spacing: 1px; padding: 8px 10px 4px 10px;")
        layout.addWidget(header)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #334155; max-height: 1px; margin: 0 8px;")
        layout.addWidget(sep)

        for name in AGENT_ICONS.keys():
            row = AgentRow(name, self)
            row.setStyleSheet("QWidget { background: transparent; border-radius: 4px; }"
                              "QWidget:hover { background: #334155; }")
            self._rows[name] = row
            layout.addWidget(row)

        layout.addStretch()

    def update_agent(self, name: str, status: str, run_count: int = 0, success_count: int = 0):
        if name in self._rows:
            self._rows[name].update_status(status, run_count, success_count)

    def reset_all(self):
        for row in self._rows.values():
            row.update_status("IDLE")
