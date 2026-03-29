"""
gui/widgets/projects_table.py
Table displaying all generated projects with GitHub links.
"""
import webbrowser
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QHeaderView, QAbstractItemView
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from datetime import datetime


class ProjectsTable(QWidget):
    """Displays a list of generated projects with GitHub links."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._projects: list[dict] = []
        self._setup()

    def _setup(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Header
        header_row = QHBoxLayout()
        title = QLabel("GENERATED PROJECTS")
        title.setStyleSheet("font-size: 11px; font-weight: 700; color: #64748b; letter-spacing: 1px;")
        self.count_lbl = QLabel("0 projects")
        self.count_lbl.setStyleSheet("font-size: 11px; color: #475569;")
        header_row.addWidget(title)
        header_row.addStretch()
        header_row.addWidget(self.count_lbl)
        layout.addLayout(header_row)

        # Table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["#", "Project Name", "Category", "Files", "Duration", "GitHub"])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 40)
        self.table.setColumnWidth(2, 130)
        self.table.setColumnWidth(3, 55)
        self.table.setColumnWidth(4, 80)
        self.table.setColumnWidth(5, 110)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.table.setStyleSheet("QTableWidget { border: none; }")

        layout.addWidget(self.table)

    def add_project(self, name: str, category: str, files: int, duration: float, github_url: str):
        """Add a new project row to the table."""
        row = self.table.rowCount()
        self.table.insertRow(row)
        self._projects.append({
            "name": name, "category": category,
            "files": files, "duration": duration, "github_url": github_url
        })

        def make_item(text: str, color: str = "#f1f5f9") -> QTableWidgetItem:
            item = QTableWidgetItem(str(text))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            item.setForeground(QColor(color))
            return item

        self.table.setItem(row, 0, make_item(str(row + 1), "#475569"))
        name_item = QTableWidgetItem(name)
        name_item.setForeground(QColor("#f1f5f9"))
        name_item.setToolTip(name)
        self.table.setItem(row, 1, name_item)
        self.table.setItem(row, 2, make_item(category, "#818cf8"))
        self.table.setItem(row, 3, make_item(str(files), "#34d399"))
        self.table.setItem(row, 4, make_item(f"{duration:.0f}s", "#94a3b8"))

        # GitHub button
        if github_url:
            btn = QPushButton("🔗 Open")
            btn.setObjectName("btnOpenGithub")
            btn.setFixedHeight(26)
            btn.setToolTip(github_url)
            btn.clicked.connect(lambda _, url=github_url: webbrowser.open(url))
            container = QWidget()
            btn_layout = QHBoxLayout(container)
            btn_layout.setContentsMargins(4, 2, 4, 2)
            btn_layout.addWidget(btn)
            self.table.setCellWidget(row, 5, container)
        else:
            self.table.setItem(row, 5, make_item("No push", "#475569"))

        self.table.scrollToBottom()
        self.count_lbl.setText(f"{len(self._projects)} project{'s' if len(self._projects) != 1 else ''}")

    def clear_all(self):
        self.table.setRowCount(0)
        self._projects.clear()
        self.count_lbl.setText("0 projects")
