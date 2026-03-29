"""
gui/widgets/stat_card.py
Animated statistics card widget for the dashboard.
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, Property
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QLinearGradient


class StatCard(QWidget):
    """A card displaying a title, value, and optional icon with accent color."""

    def __init__(self, title: str, value: str = "0", accent: str = "#6366f1", parent=None):
        super().__init__(parent)
        self.setMinimumSize(140, 100)
        self._accent = QColor(accent)
        self._setup_ui(title, value)

    def _setup_ui(self, title: str, value: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(4)

        self.value_label = QLabel(value)
        self.value_label.setObjectName("labelStatValue")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        font = self.value_label.font()
        font.setPointSize(26)
        font.setBold(True)
        self.value_label.setFont(font)

        self.title_label = QLabel(title.upper())
        self.title_label.setObjectName("labelStatLabel")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)

        layout.addWidget(self.value_label)
        layout.addWidget(self.title_label)
        layout.addStretch()

    def set_value(self, value: str):
        self.value_label.setText(str(value))

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background
        painter.setBrush(QBrush(QColor("#1e293b")))
        painter.setPen(QPen(QColor("#334155"), 1))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 10, 10)

        # Accent bar (left side)
        accent_rect = self.rect().adjusted(0, 0, -self.width() + 4, 0)
        painter.setBrush(QBrush(self._accent))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(accent_rect, 3, 3)

        painter.end()
        super().paintEvent(event)
