"""
gui/main_window.py
Main application window — integrates all tabs and connects to LoopEngine.
"""
import threading
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QTabWidget,
    QStatusBar, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, QTimer, Signal, QObject
from PySide6.QtGui import QIcon, QCloseEvent

from .styles import MAIN_STYLESHEET
from .widgets import (
    DashboardTab, LogWidget, ProjectsTable, SettingsPanel
)
from core.loop_engine import LoopEngine
from core.agent_controller import PipelineResult
from config.settings import settings
from utils.logger import logger, LogEntry


# ── Thread-safe Qt signal bridge ──────────────────────────────────────────────
class SignalBridge(QObject):
    """Marshals events from background threads to the Qt main thread."""
    log_received       = Signal(object)    # LogEntry
    pipeline_result    = Signal(object)    # PipelineResult
    status_changed     = Signal(str)       # status string
    countdown_tick     = Signal(int)       # seconds remaining
    step_update        = Signal(str, str)  # (agent_name, status)
    stats_update       = Signal()          # trigger stats refresh


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self._engine = LoopEngine()
        self._bridge = SignalBridge()
        self._paused = False
        self._stats_timer = QTimer(self)

        self._setup_window()
        self._setup_ui()
        self._connect_engine()
        self._connect_signals()
        self._connect_bridge()
        self._load_log_history()
        self._stats_timer.timeout.connect(self._refresh_stats)
        self._stats_timer.start(1000)

        logger.info("AI Project Factory initialized", source="App")

    # ─── Window setup ────────────────────────────────────────────────────────

    def _setup_window(self):
        self.setWindowTitle("🤖 AI Project Factory")
        self.setMinimumSize(1100, 750)
        self.resize(1280, 860)
        self.setStyleSheet(MAIN_STYLESHEET)
        # Center on screen
        screen = QApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(
                geo.center().x() - self.width() // 2,
                geo.center().y() - self.height() // 2
            )

    # ─── UI construction ─────────────────────────────────────────────────────

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Tab bar
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        root.addWidget(self.tabs)

        # ── Dashboard tab
        self.dashboard = DashboardTab()
        self.tabs.addTab(self.dashboard, "🏠  Dashboard")

        # ── Projects tab
        self.projects_table = ProjectsTable()
        projects_wrapper = QWidget()
        pw_layout = QVBoxLayout(projects_wrapper)
        pw_layout.setContentsMargins(16, 16, 16, 16)
        pw_layout.addWidget(self.projects_table)
        self.tabs.addTab(projects_wrapper, "📁  Projects")

        # ── Logs tab
        self.log_widget = LogWidget()
        logs_wrapper = QWidget()
        lw_layout = QVBoxLayout(logs_wrapper)
        lw_layout.setContentsMargins(16, 16, 16, 16)
        lw_layout.addWidget(self.log_widget)
        self.tabs.addTab(logs_wrapper, "📋  Logs")

        # ── Settings tab
        self.settings_panel = SettingsPanel()
        self.tabs.addTab(self.settings_panel, "⚙️  Settings")

        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready — configure API keys in Settings then press Start Loop")

    # ─── Engine ↔ Bridge connections ──────────────────────────────────────────

    def _connect_engine(self):
        """Register engine callbacks that emit bridge signals (thread-safe)."""
        def on_log(entry: LogEntry):
            self._bridge.log_received.emit(entry)

        def on_result(result: PipelineResult):
            self._bridge.pipeline_result.emit(result)
            self._bridge.stats_update.emit()

        def on_status(status: str):
            self._bridge.status_changed.emit(status)

        def on_countdown(remaining: int):
            self._bridge.countdown_tick.emit(remaining)

        def on_step(agent: str, status: str):
            self._bridge.step_update.emit(agent, status)

        logger.add_callback(on_log)
        self._engine.on_result(on_result)
        self._engine.on_status_change(on_status)
        self._engine.on_countdown(on_countdown)
        self._engine.add_step_callback(on_step)

    # ─── Qt signal ↔ slot connections ─────────────────────────────────────────

    def _connect_signals(self):
        """Connect dashboard control signals to engine/handler methods."""
        self.dashboard.start_requested.connect(self._on_start)
        self.dashboard.stop_requested.connect(self._on_stop)
        self.dashboard.pause_requested.connect(self._on_pause)
        self.dashboard.run_once_requested.connect(self._on_run_once)
        self.dashboard.delay_changed.connect(
            lambda v: settings.update(loop_delay=v)
        )
        self.dashboard.language_changed.connect(
            lambda l: settings.update(language=l)
        )
        self.settings_panel.settings_saved.connect(self._on_settings_saved)

    def _connect_bridge(self):
        """Connect bridge signals (main thread) to UI updaters."""
        self._bridge.log_received.connect(self.log_widget.append_entry)
        self._bridge.pipeline_result.connect(self._on_pipeline_result)
        self._bridge.status_changed.connect(self._on_status_changed)
        self._bridge.countdown_tick.connect(self.dashboard.set_countdown)
        self._bridge.step_update.connect(self._on_step_update)
        self._bridge.stats_update.connect(self._refresh_stats)

    # ─── Handlers ────────────────────────────────────────────────────────────

    def _on_start(self):
        errors = settings.validate()
        if errors:
            QMessageBox.warning(
                self, "Configuration Required",
                "Please configure the following in Settings tab:\n\n" + "\n".join(f"• {e}" for e in errors)
            )
            self.tabs.setCurrentIndex(3)  # Switch to Settings
            return
        self.dashboard.reset_pipeline()
        self._engine.start()

    def _on_stop(self):
        self._engine.stop()
        self._paused = False
        self.dashboard.set_paused(False)

    def _on_pause(self):
        if not self._paused:
            self._engine.pause()
            self._paused = True
            self.dashboard.set_paused(True)
        else:
            self._engine.resume()
            self._paused = False
            self.dashboard.set_paused(False)

    def _on_run_once(self):
        """Run a single pipeline iteration in a background thread."""
        errors = settings.validate()
        if errors:
            QMessageBox.warning(
                self, "Configuration Required",
                "Please configure API keys in Settings.\n\n" + "\n".join(f"• {e}" for e in errors)
            )
            self.tabs.setCurrentIndex(3)
            return

        self.dashboard.btn_run_once.setEnabled(False)
        self.dashboard.btn_start.setEnabled(False)
        self.dashboard.reset_pipeline()

        def _run():
            result = self._engine.controller.run_pipeline(language=settings.language)
            self._bridge.pipeline_result.emit(result)
            self._bridge.stats_update.emit()

        def _done():
            self.dashboard.btn_run_once.setEnabled(True)
            self.dashboard.btn_start.setEnabled(True)

        t = threading.Thread(target=_run, daemon=True)
        t.start()
        # Re-enable buttons after thread finishes
        watcher = QTimer(self)
        watcher.setInterval(500)
        def _check():
            if not t.is_alive():
                watcher.stop()
                _done()
        watcher.timeout.connect(_check)
        watcher.start()

    def _on_pipeline_result(self, result: PipelineResult):
        """Handle a completed pipeline result on the main thread."""
        if result.success and result.project:
            self.projects_table.add_project(
                name=result.project_name,
                category=result.idea.category if result.idea else "unknown",
                files=result.project.files_created if result.project else 0,
                duration=result.duration,
                github_url=result.github_url,
            )
            # Switch to projects tab to show new entry
            if self._engine.is_running:
                pass  # Don't interrupt user during loop
            else:
                self.tabs.setCurrentIndex(1)

        self.dashboard.reset_pipeline()

        if result.success:
            self.status_bar.showMessage(
                f"✓ Created: {result.project_name}  |  "
                f"Files: {result.project.files_created if result.project else 0}  |  "
                f"GitHub: {result.github_url or 'not pushed'}  |  "
                f"Duration: {result.duration:.1f}s"
            )
        else:
            self.status_bar.showMessage(f"✗ Pipeline failed: {result.error}")

    def _on_status_changed(self, status: str):
        """Handle engine status changes."""
        if status == "RUNNING":
            self.dashboard.set_running(True)
        elif status in ("STOPPED", "PAUSED"):
            if status == "STOPPED":
                self.dashboard.set_running(False)
                self.status_bar.showMessage("Engine stopped")

    def _on_step_update(self, agent: str, status: str):
        """Update pipeline progress and agent panel."""
        self.dashboard.update_pipeline_step(agent, status)
        agent_obj = getattr(self._engine.controller, agent.lower().replace("agent", "_agent"), None)
        if agent_obj:
            self.dashboard.agent_panel.update_agent(
                agent, status,
                run_count=agent_obj.run_count,
                success_count=agent_obj.success_count,
            )

    def _on_settings_saved(self):
        self.status_bar.showMessage("Settings saved — changes applied immediately")
        # Sync delay spinner
        self.dashboard.delay_spin.setValue(settings.loop_delay)

    def _refresh_stats(self):
        """Refresh dashboard stats from engine."""
        stats = self._engine.stats
        self.dashboard.update_stats(
            total=stats.total_runs,
            success=stats.successful_runs,
            failed=stats.failed_runs,
            uptime=stats.uptime,
            avg=stats.avg_duration,
        )

    def _load_log_history(self):
        """Load existing log entries on startup."""
        self.log_widget.load_history(logger.get_history())

    # ─── Lifecycle ────────────────────────────────────────────────────────────

    def closeEvent(self, event: QCloseEvent):
        if self._engine.is_running:
            reply = QMessageBox.question(
                self, "Quit",
                "The engine is running.\nStop it and quit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No,
            )
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
        self._engine.stop()
        event.accept()
