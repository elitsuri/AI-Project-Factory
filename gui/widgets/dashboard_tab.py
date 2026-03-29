"""
gui/widgets/dashboard_tab.py
Main dashboard tab: controls, stats, pipeline progress, agent panel.
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSpinBox, QComboBox, QFrame, QSplitter, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from .stat_card import StatCard
from .agent_panel import AgentPanel
from .pipeline_progress import PipelineProgress


class DashboardTab(QWidget):
    """Main control dashboard."""

    # Signals
    start_requested = Signal()
    stop_requested = Signal()
    pause_requested = Signal()
    run_once_requested = Signal()
    delay_changed = Signal(int)
    language_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup()

    def _setup(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(14)

        # ─── Header ───────────────────────────────────────────────────────
        header = QHBoxLayout()

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        app_title = QLabel("🤖 AI Project Factory")
        app_title.setObjectName("labelTitle")
        subtitle = QLabel("Autonomous project generation & GitHub deployment")
        subtitle.setObjectName("labelSubtitle")
        title_col.addWidget(app_title)
        title_col.addWidget(subtitle)

        header.addLayout(title_col)
        header.addStretch()

        self.status_badge = QLabel("● STOPPED")
        self.status_badge.setObjectName("labelStatus")
        self.status_badge.setProperty("status", "STOPPED")
        self.status_badge.setStyleSheet(
            "background: #1e293b; color: #94a3b8; padding: 4px 14px; border-radius: 12px; font-weight: 700;"
        )
        header.addWidget(self.status_badge)
        main_layout.addLayout(header)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("background: #1e293b; max-height: 1px;")
        main_layout.addWidget(sep)

        # ─── Control Buttons ──────────────────────────────────────────────
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(10)

        self.btn_start = QPushButton("▶  Start Loop")
        self.btn_start.setObjectName("btnStart")
        self.btn_start.setMinimumHeight(40)
        self.btn_start.setFixedWidth(150)
        self.btn_start.clicked.connect(self.start_requested.emit)

        self.btn_stop = QPushButton("■  Stop")
        self.btn_stop.setObjectName("btnStop")
        self.btn_stop.setMinimumHeight(40)
        self.btn_stop.setFixedWidth(100)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_requested.emit)

        self.btn_pause = QPushButton("⏸  Pause")
        self.btn_pause.setObjectName("btnPause")
        self.btn_pause.setMinimumHeight(40)
        self.btn_pause.setFixedWidth(100)
        self.btn_pause.setEnabled(False)
        self.btn_pause.clicked.connect(self.pause_requested.emit)

        self.btn_run_once = QPushButton("⚡ Run Once")
        self.btn_run_once.setObjectName("btnRunOnce")
        self.btn_run_once.setMinimumHeight(40)
        self.btn_run_once.setFixedWidth(110)
        self.btn_run_once.clicked.connect(self.run_once_requested.emit)

        # Delay control
        delay_lbl = QLabel("Delay:")
        delay_lbl.setStyleSheet("color: #64748b; font-size: 12px;")
        self.delay_spin = QSpinBox()
        self.delay_spin.setRange(5, 3600)
        self.delay_spin.setSingleStep(5)
        self.delay_spin.setValue(30)
        self.delay_spin.setSuffix("s")
        self.delay_spin.setFixedWidth(80)
        self.delay_spin.setFixedHeight(36)
        self.delay_spin.valueChanged.connect(self.delay_changed.emit)

        # Language
        lang_lbl = QLabel("Lang:")
        lang_lbl.setStyleSheet("color: #64748b; font-size: 12px;")
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English", "Hebrew"])
        self.lang_combo.setFixedWidth(100)
        self.lang_combo.setFixedHeight(36)
        self.lang_combo.currentTextChanged.connect(
            lambda t: self.language_changed.emit("he" if t == "Hebrew" else "en")
        )

        ctrl_row.addWidget(self.btn_start)
        ctrl_row.addWidget(self.btn_stop)
        ctrl_row.addWidget(self.btn_pause)
        ctrl_row.addWidget(self.btn_run_once)
        ctrl_row.addSpacing(16)
        ctrl_row.addWidget(delay_lbl)
        ctrl_row.addWidget(self.delay_spin)
        ctrl_row.addSpacing(10)
        ctrl_row.addWidget(lang_lbl)
        ctrl_row.addWidget(self.lang_combo)
        ctrl_row.addStretch()

        # Countdown
        self.countdown_lbl = QLabel("")
        self.countdown_lbl.setObjectName("labelCountdown")
        self.countdown_lbl.setStyleSheet("color: #64748b; font-size: 12px;")
        ctrl_row.addWidget(self.countdown_lbl)

        main_layout.addLayout(ctrl_row)

        # ─── Pipeline Progress ─────────────────────────────────────────────
        pipeline_container = QWidget()
        pipeline_container.setStyleSheet(
            "background: #1e293b; border-radius: 8px; border: 1px solid #334155;"
        )
        p_layout = QVBoxLayout(pipeline_container)
        p_layout.setContentsMargins(8, 8, 8, 4)
        p_layout.setSpacing(4)

        pipeline_lbl = QLabel("PIPELINE")
        pipeline_lbl.setStyleSheet("font-size: 10px; font-weight: 700; color: #64748b; letter-spacing: 1px;")
        p_layout.addWidget(pipeline_lbl)

        self.pipeline_progress = PipelineProgress()
        p_layout.addWidget(self.pipeline_progress)
        main_layout.addWidget(pipeline_container)

        # ─── Stats Row ────────────────────────────────────────────────────
        stats_row = QHBoxLayout()
        stats_row.setSpacing(12)

        self.stat_total = StatCard("Projects Created", "0", "#6366f1")
        self.stat_success = StatCard("Successful", "0", "#10b981")
        self.stat_failed = StatCard("Failed", "0", "#ef4444")
        self.stat_uptime = StatCard("Uptime", "0s", "#f59e0b")
        self.stat_avg = StatCard("Avg Duration", "N/A", "#8b5cf6")

        for card in [self.stat_total, self.stat_success, self.stat_failed,
                     self.stat_uptime, self.stat_avg]:
            card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            card.setFixedHeight(90)
            stats_row.addWidget(card)

        main_layout.addLayout(stats_row)

        # ─── Agent Panel ──────────────────────────────────────────────────
        agents_container = QWidget()
        agents_container.setStyleSheet(
            "background: #1e293b; border-radius: 8px; border: 1px solid #334155;"
        )
        self.agent_panel = AgentPanel()
        a_layout = QVBoxLayout(agents_container)
        a_layout.setContentsMargins(0, 0, 0, 8)
        a_layout.addWidget(self.agent_panel)
        main_layout.addWidget(agents_container)

        main_layout.addStretch()

    # ─── Public updaters ──────────────────────────────────────────────────

    def set_running(self, running: bool):
        self.btn_start.setEnabled(not running)
        self.btn_stop.setEnabled(running)
        self.btn_pause.setEnabled(running)
        self.btn_run_once.setEnabled(not running)

        if running:
            self.status_badge.setText("● RUNNING")
            self.status_badge.setStyleSheet(
                "background: #064e3b; color: #34d399; padding: 4px 14px; border-radius: 12px; font-weight: 700;"
            )
        else:
            self.status_badge.setText("● STOPPED")
            self.status_badge.setStyleSheet(
                "background: #1e293b; color: #94a3b8; padding: 4px 14px; border-radius: 12px; font-weight: 700;"
            )

    def set_paused(self, paused: bool):
        if paused:
            self.btn_pause.setText("▶ Resume")
            self.status_badge.setText("⏸ PAUSED")
            self.status_badge.setStyleSheet(
                "background: #451a03; color: #fbbf24; padding: 4px 14px; border-radius: 12px; font-weight: 700;"
            )
        else:
            self.btn_pause.setText("⏸  Pause")
            self.status_badge.setText("● RUNNING")
            self.status_badge.setStyleSheet(
                "background: #064e3b; color: #34d399; padding: 4px 14px; border-radius: 12px; font-weight: 700;"
            )

    def set_countdown(self, remaining: int):
        if remaining > 0:
            self.countdown_lbl.setText(f"⏱ Next run in {remaining}s")
        else:
            self.countdown_lbl.setText("")

    def update_stats(self, total: int, success: int, failed: int, uptime: str, avg: str):
        self.stat_total.set_value(str(total))
        self.stat_success.set_value(str(success))
        self.stat_failed.set_value(str(failed))
        self.stat_uptime.set_value(uptime)
        self.stat_avg.set_value(avg)

    def update_pipeline_step(self, agent_name: str, status: str):
        self.pipeline_progress.update_step(agent_name, status)

    def reset_pipeline(self):
        self.pipeline_progress.reset()
