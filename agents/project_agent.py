"""
agents/project_agent.py
Creates real project files and directories on disk.
"""
import shutil
from pathlib import Path
from dataclasses import dataclass
from .base_agent import BaseAgent
from .code_agent import GeneratedCode
from config.settings import settings
from utils.helpers import slugify, unique_id
from utils.logger import logger


@dataclass
class CreatedProject:
    name: str
    slug: str
    path: Path
    files_created: int
    github_url: str = ""


class ProjectAgent(BaseAgent):
    """Writes generated code to the filesystem as a real project."""

    def __init__(self):
        super().__init__("ProjectAgent")

    def run(self, code: GeneratedCode) -> CreatedProject:
        """Create project directory structure with all files."""
        slug = slugify(code.project_name) or f"project-{unique_id(code.project_name)}"
        uid = unique_id(slug)
        project_dir = settings.OUTPUT_DIR / f"{slug}-{uid}"

        logger.info(f"Creating project at: {project_dir}", source=self.name)

        # Clean up existing directory if present
        if project_dir.exists():
            shutil.rmtree(project_dir)

        project_dir.mkdir(parents=True, exist_ok=True)

        files_created = 0
        for relative_path, content in code.files.items():
            file_path = project_dir / relative_path
            file_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                file_path.write_text(content, encoding="utf-8")
                files_created += 1
                logger.debug(f"Created: {relative_path}", source=self.name)
            except Exception as e:
                logger.error(f"Failed to write {relative_path}: {e}", source=self.name)

        # Ensure output dir has the project
        settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        logger.success(
            f"Project created: {project_dir.name} ({files_created} files)",
            source=self.name,
        )

        return CreatedProject(
            name=code.project_name,
            slug=slug,
            path=project_dir,
            files_created=files_created,
        )
