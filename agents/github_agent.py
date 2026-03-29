"""
agents/github_agent.py
Full GitHub integration: create repo, commit, push all project files.
Uses PyGithub for API + subprocess/GitPython for git operations.
"""
import subprocess
import time
from pathlib import Path
from dataclasses import dataclass
from .base_agent import BaseAgent
from .project_agent import CreatedProject
from config.settings import settings
from utils.helpers import slugify, unique_id, retry
from utils.logger import logger


@dataclass
class GitHubResult:
    repo_name: str
    repo_url: str
    pushed: bool
    error: str = ""


class GitHubAgent(BaseAgent):
    """Creates GitHub repo and pushes project code."""

    def __init__(self):
        super().__init__("GitHubAgent")
        self._github = None

    def _get_github(self):
        if self._github is None:
            from github import Github
            self._github = Github(settings.GITHUB_TOKEN)
        return self._github

    def _make_repo_name(self, project_name: str) -> str:
        """Generate a unique, valid GitHub repo name."""
        base = slugify(project_name)
        if not base:
            base = "project"
        uid = unique_id(base)
        return f"{base}-{uid}"

    @retry(max_attempts=3, delay=5.0, exceptions=(Exception,))
    def _create_github_repo(self, repo_name: str, description: str) -> str:
        """Create repository on GitHub and return its clone URL."""
        gh = self._get_github()
        user = gh.get_user()

        # Check if repo already exists
        try:
            existing = user.get_repo(repo_name)
            logger.warning(f"Repo exists: {repo_name}, using it", source=self.name)
            return existing.clone_url
        except Exception:
            pass

        repo = user.create_repo(
            name=repo_name,
            description=description[:255] if description else "",
            private=settings.create_private_repos,
            auto_init=False,
            has_issues=True,
            has_wiki=False,
        )

        logger.success(f"Created repo: {repo.html_url}", source=self.name)
        return repo.clone_url

    def _git_init_and_push(self, project_path: Path, repo_url: str, repo_name: str) -> bool:
        """Initialize local git repo and push to GitHub."""
        # Build authenticated URL
        token = settings.GITHUB_TOKEN
        username = settings.GITHUB_USERNAME
        auth_url = repo_url.replace(
            "https://",
            f"https://{username}:{token}@"
        )

        commands = [
            ["git", "init"],
            ["git", "config", "user.email", "ai-factory@github.com"],
            ["git", "config", "user.name", "AI Project Factory"],
            ["git", "add", "."],
            ["git", "commit", "-m", "🚀 Initial commit: AI-generated project"],
            ["git", "branch", "-M", "main"],
            ["git", "remote", "add", "origin", auth_url],
            ["git", "push", "-u", "origin", "main"],
        ]

        for cmd in commands:
            result = subprocess.run(
                cmd,
                cwd=str(project_path),
                capture_output=True,
                text=True,
                timeout=60,
            )
            if result.returncode != 0:
                # Ignore non-fatal errors
                cmd_str = " ".join(cmd[:3])
                if "already exists" in result.stderr.lower():
                    continue
                if cmd[0:2] == ["git", "commit"] and "nothing to commit" in result.stdout:
                    continue
                logger.error(f"Git error [{cmd_str}]: {result.stderr[:200]}", source=self.name)
                if cmd[-1] in ("main",) and "push" in cmd:
                    return False
        return True

    def run(self, project: CreatedProject) -> GitHubResult:
        """Create GitHub repo and push project."""
        repo_name = self._make_repo_name(project.name)
        description = f"AI-generated project: {project.name}"

        logger.info(f"Creating GitHub repo: {repo_name}", source=self.name)

        if not settings.GITHUB_TOKEN:
            logger.warning("No GitHub token — skipping push", source=self.name)
            return GitHubResult(
                repo_name=repo_name,
                repo_url=f"https://github.com/{settings.GITHUB_USERNAME}/{repo_name}",
                pushed=False,
                error="No GitHub token configured",
            )

        try:
            clone_url = self._create_github_repo(repo_name, description)
            html_url = clone_url.replace(".git", "").replace(
                "https://github.com/", "https://github.com/"
            )

            pushed = self._git_init_and_push(project.path, clone_url, repo_name)

            if pushed:
                logger.success(f"Pushed to: https://github.com/{settings.GITHUB_USERNAME}/{repo_name}", source=self.name)
            else:
                logger.warning(f"Repo created but push may have failed: {repo_name}", source=self.name)

            return GitHubResult(
                repo_name=repo_name,
                repo_url=f"https://github.com/{settings.GITHUB_USERNAME}/{repo_name}",
                pushed=pushed,
            )

        except Exception as e:
            logger.error(f"GitHub operation failed: {e}", source=self.name)
            return GitHubResult(
                repo_name=repo_name,
                repo_url="",
                pushed=False,
                error=str(e),
            )
