"""
agents/prompt_agent.py
Uses OpenAI GPT to build detailed, structured prompts for code generation.
"""
import openai
from dataclasses import dataclass
from .base_agent import BaseAgent
from .idea_agent import ProjectIdea
from config.settings import settings
from utils.helpers import retry
from utils.logger import logger


@dataclass
class DetailedPrompt:
    project_name: str
    description: str
    architecture: str
    backend_spec: str
    frontend_spec: str
    database_spec: str
    api_endpoints: str
    models: str
    features: list[str]
    raw_prompt: str


class PromptAgent(BaseAgent):
    """Generates detailed architectural prompts using OpenAI."""

    SYSTEM_PROMPT = """You are a senior software architect. Given a project idea, produce a detailed 
technical specification in JSON format. Be specific, production-ready, and comprehensive.
Respond ONLY with valid JSON - no markdown, no extra text."""

    def __init__(self):
        super().__init__("PromptAgent")
        self._client = None

    def _get_client(self) -> openai.OpenAI:
        if self._client is None:
            self._client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        return self._client

    def _build_user_prompt(self, idea: ProjectIdea) -> str:
        return f"""Project: {idea.title}
Description: {idea.description}
Category: {idea.category}
Tech Stack: {', '.join(idea.tech_stack)}
Complexity: {idea.complexity}

Generate a detailed technical specification with these exact JSON keys:
{{
  "project_name": "...",
  "description": "...",
  "architecture": "describe the overall architecture",
  "backend_spec": "describe backend modules, auth, business logic",
  "frontend_spec": "describe UI pages, components, state management",
  "database_spec": "describe tables/collections with fields and relationships",
  "api_endpoints": "list main REST endpoints with methods and params",
  "models": "list main data models with fields",
  "features": ["feature1", "feature2", "feature3", "feature4", "feature5"]
}}"""

    @retry(max_attempts=3, delay=5.0, exceptions=(openai.APIError, openai.RateLimitError, Exception))
    def run(self, idea: ProjectIdea) -> DetailedPrompt:
        """Call OpenAI to generate detailed project spec."""
        import json

        logger.info(f"Generating prompt for: {idea.title}", source=self.name)
        client = self._get_client()

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": self._build_user_prompt(idea)},
            ],
            temperature=0.7,
            max_tokens=2000,
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content
        data = json.loads(content)

        prompt = DetailedPrompt(
            project_name=data.get("project_name", idea.title),
            description=data.get("description", idea.description),
            architecture=data.get("architecture", ""),
            backend_spec=data.get("backend_spec", ""),
            frontend_spec=data.get("frontend_spec", ""),
            database_spec=data.get("database_spec", ""),
            api_endpoints=data.get("api_endpoints", ""),
            models=data.get("models", ""),
            features=data.get("features", []),
            raw_prompt=content,
        )

        logger.success(f"Prompt ready for: {idea.title}", source=self.name)
        return prompt

    def _fallback_prompt(self, idea: ProjectIdea) -> DetailedPrompt:
        """Generate a basic prompt without AI if API is unavailable."""
        logger.warning("Using fallback prompt generation", source=self.name)
        return DetailedPrompt(
            project_name=idea.title,
            description=idea.description,
            architecture=f"REST API backend with {idea.tech_stack[0] if idea.tech_stack else 'FastAPI'}, "
                         f"frontend SPA, and relational database",
            backend_spec=f"FastAPI application with authentication, CRUD operations, and business logic",
            frontend_spec="React SPA with component-based architecture, routing, and state management",
            database_spec="PostgreSQL with proper indexing, foreign keys, and migrations",
            api_endpoints="GET/POST/PUT/DELETE /api/v1/items, POST /api/v1/auth/login, POST /api/v1/auth/register",
            models="User(id, email, password_hash, created_at), Item(id, title, description, user_id, created_at)",
            features=[
                "User authentication with JWT",
                "CRUD operations for main resources",
                "RESTful API with proper status codes",
                "Database migrations with Alembic",
                "Docker containerization",
            ],
            raw_prompt="",
        )

    def safe_run(self, idea: ProjectIdea):
        """Run with fallback if OpenAI unavailable."""
        if not settings.OPENAI_API_KEY:
            success, result = True, self._fallback_prompt(idea)
            self.run_count += 1
            self.success_count += 1
            return success, result
        return super().safe_run(idea)
