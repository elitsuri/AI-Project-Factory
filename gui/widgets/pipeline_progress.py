"""
gui/widgets/pipeline_progress.py
Visual step-by-step pipeline progress indicator.
"""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QVBoxLayout, QFrame
from PySide6.QtCore import Qt


PIPELINE_STEPS = [
    ("IdeaAgent",        "💡 Idea"),
    ("PromptAgent",      "📝 Prompt"),
    ("CodeAgent",        "⚙️ Code"),
    ("EnhancementAgent", "✨ Enhance"),
    ("ProjectAgent",     "📁 Write"),
    ("GitHubAgent",      "🐙 GitHub"),
]

STATUS_STYLES = {
    "idle":    ("background: #1e293b; border: 1px solid #334155; color: #475569;", "●"),
    "running": ("background: #451a03; border: 1px solid #f59e0b; color: #fbbf24;", "◉"),
    "success": ("background: #064e3b; border: 1px solid #10b981; color: #34d399;", "✓"),
    "warning": ("background: #1c1917; border: 1px solid #78716c; color: #a8a29e;", "~"),
    "error":   ("background: #450a0a; border: 1px solid #ef4444; color: #f87171;", "✗"),
}


class StepIndicator(QWidget):
    def __init__(self, label: str, parent=None):
        super().__init__(parent)
        self._label = label
        self._setup()

    def _setup(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.icon_lbl = QLabel("●")
        self.icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_lbl.setFixedSize(28, 28)
        self.icon_lbl.setStyleSheet(
            "border-radius: 14px; font-size: 14px; " + STATUS_STYLES["idle"][0]
        )

        self.text_lbl = QLabel(self._label)
        self.text_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_lbl.setStyleSheet("font-size: 10px; color: #475569;")
        self.text_lbl.setWordWrap(True)
        self.text_lbl.setFixedWidth(64)

        layout.addWidget(self.icon_lbl, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(self.text_lbl, alignment=Qt.AlignmentFlag.AlignHCenter)

    def set_status(self, status: str):
        style, icon = STATUS_STYLES.get(status, STATUS_STYLES["idle"])
        self.icon_lbl.setText(icon)
        self.icon_lbl.setStyleSheet(f"border-radius: 14px; font-size: 14px; {style}")
        if status == "running":
            self.text_lbl.setStyleSheet("font-size: 10px; color: #fbbf24; font-weight: 700;")
        elif status == "success":
            self.text_lbl.setStyleSheet("font-size: 10px; color: #34d399;")
        elif status == "error":
            self.text_lbl.setStyleSheet("font-size: 10px; color: #f87171;")
        else:
            self.text_lbl.setStyleSheet("font-size: 10px; color: #475569;")


class PipelineProgress(QWidget):
    """Horizontal step progress bar showing pipeline execution state."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._indicators: dict[str, StepIndicator] = {}
        self._setup()

    def _setup(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(0)

        for i, (agent_name, label) in enumerate(PIPELINE_STEPS):
            indicator = StepIndicator(label, self)
            self._indicators[agent_name] = indicator
            layout.addWidget(indicator)

            if i < len(PIPELINE_STEPS) - 1:
                arrow = QLabel("→")
                arrow.setAlignment(Qt.AlignmentFlag.AlignCenter)
                arrow.setStyleSheet("color: #334155; font-size: 16px; padding-bottom: 16px;")
                layout.addWidget(arrow)

    def update_step(self, agent_name: str, status: str):
        """Update a single step's visual status."""
        if agent_name in self._indicators:
            self._indicators[agent_name].set_status(status)

    def reset(self):
        """Reset all steps to idle."""
        for indicator in self._indicators.values():
            indicator.set_status("idle")
