"""
agents/base_agent.py
Abstract base class for all agents.
"""
import time
from abc import ABC, abstractmethod
from utils.logger import logger
from utils.helpers import retry
from config.settings import settings


class AgentStatus:
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    ERROR = "ERROR"
    SUCCESS = "SUCCESS"


class BaseAgent(ABC):
    """Base agent with status tracking, logging, and retry support."""

    def __init__(self, name: str):
        self.name = name
        self.status: str = AgentStatus.IDLE
        self.last_error: str = ""
        self.run_count: int = 0
        self.success_count: int = 0
        self._start_time: float = 0.0

    def _set_running(self):
        self.status = AgentStatus.RUNNING
        self._start_time = time.time()
        logger.info(f"Starting", source=self.name)

    def _set_success(self):
        self.status = AgentStatus.SUCCESS
        self.run_count += 1
        self.success_count += 1
        elapsed = time.time() - self._start_time
        logger.success(f"Completed in {elapsed:.1f}s", source=self.name)

    def _set_error(self, err: str):
        self.status = AgentStatus.ERROR
        self.run_count += 1
        self.last_error = err
        logger.error(f"Failed: {err}", source=self.name)

    def _set_idle(self):
        self.status = AgentStatus.IDLE

    @abstractmethod
    def run(self, *args, **kwargs):
        """Execute agent task. Must be implemented by subclass."""
        pass

    def safe_run(self, *args, **kwargs):
        """Run with error handling. Returns (success, result)."""
        self._set_running()
        try:
            result = self.run(*args, **kwargs)
            self._set_success()
            return True, result
        except Exception as e:
            self._set_error(str(e))
            return False, None
        finally:
            self._set_idle()

    @property
    def success_rate(self) -> float:
        if self.run_count == 0:
            return 0.0
        return (self.success_count / self.run_count) * 100
