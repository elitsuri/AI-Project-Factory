"""
core/loop_engine.py
The infinite loop engine. Runs pipelines continuously in a background thread.
Supports safe start/stop, configurable delay, and result callbacks.
"""
import threading
import time
from typing import Callable, Optional
from dataclasses import dataclass, field
from .agent_controller import AgentController, PipelineResult
from config.settings import settings
from utils.logger import logger
from utils.helpers import format_duration


@dataclass
class EngineStats:
    total_runs: int = 0
    successful_runs: int = 0
    failed_runs: int = 0
    total_duration: float = 0.0
    start_time: float = 0.0
    projects: list = field(default_factory=list)

    @property
    def success_rate(self) -> float:
        if self.total_runs == 0:
            return 0.0
        return (self.successful_runs / self.total_runs) * 100

    @property
    def uptime(self) -> str:
        if self.start_time == 0:
            return "0s"
        return format_duration(time.time() - self.start_time)

    @property
    def avg_duration(self) -> str:
        if self.successful_runs == 0:
            return "N/A"
        avg = self.total_duration / self.successful_runs
        return format_duration(avg)


class LoopEngine:
    """Manages the background project generation loop."""

    def __init__(self):
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._running = False
        self._paused = False
        self._pause_event = threading.Event()
        self._pause_event.set()  # Not paused initially

        self.controller = AgentController()
        self.stats = EngineStats()

        # Callbacks
        self._result_callbacks: list[Callable[[PipelineResult], None]] = []
        self._status_callbacks: list[Callable[[str], None]] = []
        self._countdown_callbacks: list[Callable[[int], None]] = []

    # ─── Callback registration ──────────────────────────────────────────────

    def on_result(self, cb: Callable[[PipelineResult], None]):
        self._result_callbacks.append(cb)

    def on_status_change(self, cb: Callable[[str], None]):
        self._status_callbacks.append(cb)

    def on_countdown(self, cb: Callable[[int], None]):
        self._countdown_callbacks.append(cb)

    def add_step_callback(self, cb: Callable[[str, str], None]):
        self.controller.add_step_callback(cb)

    # ─── Control ────────────────────────────────────────────────────────────

    def start(self):
        if self._running:
            logger.warning("Engine already running", source="LoopEngine")
            return
        self._stop_event.clear()
        self._pause_event.set()
        self._running = True
        self.stats.start_time = time.time()
        self._thread = threading.Thread(target=self._loop, daemon=True, name="LoopEngine")
        self._thread.start()
        self._notify_status("RUNNING")
        logger.success("Loop engine started", source="LoopEngine")

    def stop(self):
        if not self._running:
            return
        logger.info("Stopping loop engine...", source="LoopEngine")
        self._stop_event.set()
        self._pause_event.set()  # Unblock if paused
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=10)
        self._notify_status("STOPPED")
        logger.info("Loop engine stopped", source="LoopEngine")

    def pause(self):
        self._paused = True
        self._pause_event.clear()
        self._notify_status("PAUSED")
        logger.info("Loop engine paused", source="LoopEngine")

    def resume(self):
        self._paused = False
        self._pause_event.set()
        self._notify_status("RUNNING")
        logger.info("Loop engine resumed", source="LoopEngine")

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def is_paused(self) -> bool:
        return self._paused

    # ─── Main Loop ──────────────────────────────────────────────────────────

    def _loop(self):
        """The main infinite project generation loop."""
        while not self._stop_event.is_set():
            # Wait if paused
            self._pause_event.wait()
            if self._stop_event.is_set():
                break

            # Run one pipeline
            self.stats.total_runs += 1
            logger.info(
                f"Starting run #{self.stats.total_runs}",
                source="LoopEngine",
            )

            try:
                result = self.controller.run_pipeline(
                    language=settings.language,
                )
                if result.success:
                    self.stats.successful_runs += 1
                    self.stats.total_duration += result.duration
                    self.stats.projects.append({
                        "name": result.project_name,
                        "url": result.github_url,
                        "duration": result.duration,
                        "files": result.project.files_created if result.project else 0,
                    })
                else:
                    self.stats.failed_runs += 1
                    logger.error(f"Pipeline failed: {result.error}", source="LoopEngine")

                self._notify_result(result)

            except Exception as e:
                self.stats.failed_runs += 1
                logger.error(f"Unexpected pipeline error: {e}", source="LoopEngine")
                result = PipelineResult(error=str(e))
                self._notify_result(result)

            # Countdown delay before next run
            if not self._stop_event.is_set():
                delay = settings.loop_delay
                for remaining in range(delay, 0, -1):
                    if self._stop_event.is_set():
                        break
                    self._notify_countdown(remaining)
                    time.sleep(1)
                self._notify_countdown(0)

        self._running = False

    # ─── Notifications ────────────────────────────────────────────────────

    def _notify_result(self, result: PipelineResult):
        for cb in self._result_callbacks:
            try:
                cb(result)
            except Exception:
                pass

    def _notify_status(self, status: str):
        for cb in self._status_callbacks:
            try:
                cb(status)
            except Exception:
                pass

    def _notify_countdown(self, remaining: int):
        for cb in self._countdown_callbacks:
            try:
                cb(remaining)
            except Exception:
                pass
