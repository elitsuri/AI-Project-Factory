"""
config/settings.py
Centralized configuration management.
Loads from environment variables / .env file.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()


class Settings:
    """Singleton configuration object."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self):
        self.OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
        self.GOOGLE_API_KEY: str = os.getenv("GOOGLE_API_KEY", "")
        self.GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
        self.GITHUB_USERNAME: str = os.getenv("GITHUB_USERNAME", "elitsuri")
        self.LOOP_DELAY: int = int(os.getenv("LOOP_DELAY", "30"))
        self.OUTPUT_DIR: Path = Path(os.getenv("OUTPUT_DIR", "./output_projects"))
        self.DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "en")
        self.MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", "3"))

        # Runtime-mutable settings (overridable via GUI)
        self.loop_delay: int = self.LOOP_DELAY
        self.language: str = self.DEFAULT_LANGUAGE
        self.auto_push: bool = True
        self.create_private_repos: bool = False

    def update(self, **kwargs):
        """Update runtime settings dynamically."""
        for key, value in kwargs.items():
            setattr(self, key, value)

    def validate(self) -> list[str]:
        """Return list of missing critical settings."""
        errors = []
        if not self.OPENAI_API_KEY:
            errors.append("OPENAI_API_KEY is not set")
        if not self.GOOGLE_API_KEY:
            errors.append("GOOGLE_API_KEY is not set")
        if not self.GITHUB_TOKEN:
            errors.append("GITHUB_TOKEN is not set")
        return errors


settings = Settings()
