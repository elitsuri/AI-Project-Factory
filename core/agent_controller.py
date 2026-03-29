"""
core/agent_controller.py
Orchestrates the full pipeline: Idea → Prompt → Code → Enhance → Project → GitHub
"""
import time
from dataclasses import dataclass, field
from typing import Optional, Callable
from agents import (
    IdeaAgent, PromptAgent, CodeAgent,
    EnhancementAgent, ProjectAgent, GitHubAgent,
    ProjectIdea, DetailedPrompt, GeneratedCode, CreatedProject, GitHubResult,
)
from config.settings import settings
from utils.logger import logger


@dataclass
class PipelineResult:
    idea: Optional[ProjectIdea] = None
    prompt: Optional[DetailedPrompt] = None
    code: Optional[GeneratedCode] = None
    project: Optional[CreatedProject] = None
    github: Optional[GitHubResult] = None
    success: bool = False
    error: str = ""
    duration: float = 0.0

    @property
    def github_url(self) -> str:
        if self.github:
            return self.github.repo_url
        return ""

    @property
    def project_name(self) -> str:
        if self.idea:
            return self.idea.title
        return "Unknown"


class AgentController:
    """Runs the full project generation pipeline."""

    def __init__(self):
        self.idea_agent = IdeaAgent()
        self.prompt_agent = PromptAgent()
        self.code_agent = CodeAgent()
        self.enhancement_agent = EnhancementAgent()
        self.project_agent = ProjectAgent()
        self.github_agent = GitHubAgent()

        self._step_callbacks: list[Callable[[str, str], None]] = []
        self.total_projects: int = 0
        self.successful_projects: int = 0

    def add_step_callback(self, cb: Callable[[str, str], None]):
        """Register callback(step_name, status) called at each pipeline step."""
        self._step_callbacks.append(cb)

    def _notify(self, step: str, status: str):
        for cb in self._step_callbacks:
            try:
                cb(step, status)
            except Exception:
                pass

    def run_pipeline(self, language: str = None, category: str = None) -> PipelineResult:
        """Execute full project generation pipeline once."""
        lang = language or settings.language
        start = time.time()
        result = PipelineResult()

        # ── Step 1: Generate Idea ──────────────────────────────────────────
        self._notify("IdeaAgent", "running")
        ok, idea = self.idea_agent.safe_run(lang, category)
        if not ok or idea is None:
            result.error = "Failed to generate project idea"
            self._notify("IdeaAgent", "error")
            return result
        result.idea = idea
        self._notify("IdeaAgent", "success")
        logger.info(f"Pipeline: Idea = '{idea.title}'", source="Controller")

        # ── Step 2: Build Prompt ───────────────────────────────────────────
        self._notify("PromptAgent", "running")
        ok, prompt = self.prompt_agent.safe_run(idea)
        if not ok or prompt is None:
            result.error = "Failed to generate prompt"
            self._notify("PromptAgent", "error")
            return result
        result.prompt = prompt
        self._notify("PromptAgent", "success")

        # ── Step 3: Generate Code ──────────────────────────────────────────
        self._notify("CodeAgent", "running")
        ok, code = self.code_agent.safe_run(prompt)
        if not ok or code is None:
            result.error = "Failed to generate code"
            self._notify("CodeAgent", "error")
            return result
        result.code = code
        self._notify("CodeAgent", "success")

        # ── Step 4: Enhance Code ───────────────────────────────────────────
        self._notify("EnhancementAgent", "running")
        ok, enhanced = self.enhancement_agent.safe_run(code)
        if ok and enhanced:
            result.code = enhanced
        self._notify("EnhancementAgent", "success" if ok else "error")

        # ── Step 5: Write Project Files ────────────────────────────────────
        self._notify("ProjectAgent", "running")
        ok, project = self.project_agent.safe_run(result.code)
        if not ok or project is None:
            result.error = "Failed to write project files"
            self._notify("ProjectAgent", "error")
            return result
        result.project = project
        self._notify("ProjectAgent", "success")

        # ── Step 6: Push to GitHub ─────────────────────────────────────────
        if settings.auto_push:
            self._notify("GitHubAgent", "running")
            ok, github = self.github_agent.safe_run(project)
            if ok and github:
                result.github = github
                if github.repo_url:
                    result.project.github_url = github.repo_url
            self._notify("GitHubAgent", "success" if (ok and github and github.pushed) else "warning")

        result.success = True
        result.duration = time.time() - start
        self.total_projects += 1
        self.successful_projects += 1

        logger.success(
            f"Pipeline complete: '{idea.title}' in {result.duration:.1f}s",
            source="Controller",
        )
        return result

    @property
    def agent_statuses(self) -> dict[str, str]:
        return {
            "IdeaAgent": self.idea_agent.status,
            "PromptAgent": self.prompt_agent.status,
            "CodeAgent": self.code_agent.status,
            "EnhancementAgent": self.enhancement_agent.status,
            "ProjectAgent": self.project_agent.status,
            "GitHubAgent": self.github_agent.status,
        }
