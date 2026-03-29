"""
gui/widgets/settings_panel.py
Settings configuration panel for API keys and runtime options.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QGroupBox,
    QLineEdit, QSpinBox, QComboBox, QCheckBox, QPushButton, QLabel
)
from PySide6.QtCore import Signal, Qt
from config.settings import settings


class SettingsPanel(QWidget):
    """Panel for configuring API keys and runtime behavior."""

    settings_saved = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup()
        self._load_current()

    def _setup(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(16)

        title = QLabel("⚙️  Settings")
        title.setStyleSheet("font-size: 18px; font-weight: 700; color: #818cf8; padding-bottom: 4px;")
        main_layout.addWidget(title)

        # ─── API Keys ────────────────────────────────────────────────────
        api_group = QGroupBox("API Keys")
        api_form = QFormLayout(api_group)
        api_form.setSpacing(12)
        api_form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.openai_key = QLineEdit()
        self.openai_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.openai_key.setPlaceholderText("sk-...")
        self.openai_key.setToolTip("OpenAI API Key for prompt generation (GPT-4o-mini)")

        self.google_key = QLineEdit()
        self.google_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.google_key.setPlaceholderText("AIza...")
        self.google_key.setToolTip("Google AI Studio API Key for code generation (Gemini)")

        self.github_token = QLineEdit()
        self.github_token.setEchoMode(QLineEdit.EchoMode.Password)
        self.github_token.setPlaceholderText("ghp_...")
        self.github_token.setToolTip("GitHub Personal Access Token with 'repo' scope")

        self.github_username = QLineEdit()
        self.github_username.setPlaceholderText("elitsuri")

        show_btn = QPushButton("👁 Show/Hide Keys")
        show_btn.setObjectName("btnClearLogs")
        show_btn.setFixedWidth(130)
        show_btn.clicked.connect(self._toggle_visibility)
        self._keys_visible = False

        api_form.addRow("OpenAI API Key:", self.openai_key)
        api_form.addRow("Google API Key:", self.google_key)
        api_form.addRow("GitHub Token:", self.github_token)
        api_form.addRow("GitHub Username:", self.github_username)
        api_form.addRow("", show_btn)
        main_layout.addWidget(api_group)

        # ─── Runtime Settings ────────────────────────────────────────────
        runtime_group = QGroupBox("Runtime Configuration")
        runtime_form = QFormLayout(runtime_group)
        runtime_form.setSpacing(12)
        runtime_form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        self.loop_delay = QSpinBox()
        self.loop_delay.setRange(5, 3600)
        self.loop_delay.setSingleStep(5)
        self.loop_delay.setSuffix(" sec")
        self.loop_delay.setFixedWidth(120)
        self.loop_delay.setToolTip("Delay between project generation cycles")

        self.language_combo = QComboBox()
        self.language_combo.addItems(["English (en)", "Hebrew (he)"])
        self.language_combo.setFixedWidth(180)

        self.auto_push = QCheckBox("Automatically push projects to GitHub")
        self.auto_push.setChecked(True)

        self.private_repos = QCheckBox("Create private repositories")
        self.private_repos.setChecked(False)

        runtime_form.addRow("Loop Delay:", self.loop_delay)
        runtime_form.addRow("Language:", self.language_combo)
        runtime_form.addRow("", self.auto_push)
        runtime_form.addRow("", self.private_repos)
        main_layout.addWidget(runtime_group)

        # ─── Output Path ─────────────────────────────────────────────────
        output_group = QGroupBox("Output")
        output_form = QFormLayout(output_group)
        output_form.setSpacing(12)

        self.output_dir = QLineEdit()
        self.output_dir.setReadOnly(True)
        self.output_dir.setPlaceholderText("./output_projects")

        output_form.addRow("Output Directory:", self.output_dir)
        main_layout.addWidget(output_group)

        # ─── Save Button ─────────────────────────────────────────────────
        btn_row = QHBoxLayout()
        self.save_btn = QPushButton("💾  Save Settings")
        self.save_btn.setObjectName("btnSaveSettings")
        self.save_btn.setFixedHeight(38)
        self.save_btn.clicked.connect(self._save)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #34d399; font-size: 12px;")

        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.status_lbl)
        btn_row.addStretch()
        main_layout.addLayout(btn_row)
        main_layout.addStretch()

    def _load_current(self):
        """Load current settings into fields."""
        self.openai_key.setText(settings.OPENAI_API_KEY)
        self.google_key.setText(settings.GOOGLE_API_KEY)
        self.github_token.setText(settings.GITHUB_TOKEN)
        self.github_username.setText(settings.GITHUB_USERNAME)
        self.loop_delay.setValue(settings.loop_delay)
        self.output_dir.setText(str(settings.OUTPUT_DIR))
        lang_index = 1 if settings.language == "he" else 0
        self.language_combo.setCurrentIndex(lang_index)
        self.auto_push.setChecked(settings.auto_push)
        self.private_repos.setChecked(settings.create_private_repos)

    def _toggle_visibility(self):
        self._keys_visible = not self._keys_visible
        mode = QLineEdit.EchoMode.Normal if self._keys_visible else QLineEdit.EchoMode.Password
        for field in [self.openai_key, self.google_key, self.github_token]:
            field.setEchoMode(mode)

    def _save(self):
        """Apply and persist settings."""
        settings.OPENAI_API_KEY = self.openai_key.text().strip()
        settings.GOOGLE_API_KEY = self.google_key.text().strip()
        settings.GITHUB_TOKEN = self.github_token.text().strip()
        settings.GITHUB_USERNAME = self.github_username.text().strip()
        settings.loop_delay = self.loop_delay.value()
        lang_text = self.language_combo.currentText()
        settings.language = "he" if "he" in lang_text else "en"
        settings.auto_push = self.auto_push.isChecked()
        settings.create_private_repos = self.private_repos.isChecked()

        self.status_lbl.setText("✓ Settings saved")
        from PySide6.QtCore import QTimer
        QTimer.singleShot(3000, lambda: self.status_lbl.setText(""))
        self.settings_saved.emit()

    def validate(self) -> list[str]:
        """Return validation errors."""
        errors = []
        if not self.openai_key.text().strip():
            errors.append("OpenAI API Key is required")
        if not self.google_key.text().strip():
            errors.append("Google API Key is required")
        if not self.github_token.text().strip():
            errors.append("GitHub Token is required")
        return errors
