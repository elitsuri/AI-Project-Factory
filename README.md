# 🤖 AI Project Factory

> Autonomous project generation & GitHub deployment system with a full GUI.

Generates complete, production-ready software projects 24/7 using OpenAI + Google Gemini, creates real files on disk, and pushes them to your GitHub automatically.

---

## ✨ Features

- **Infinite Loop Engine** — generates projects continuously with configurable delay
- **6-Stage AI Pipeline** — Idea → Prompt → Code → Enhance → Write → GitHub
- **Full GUI** (PySide6) — dark theme, real-time logs, agent status, pipeline progress
- **OpenAI GPT-4o-mini** — architectural spec generation
- **Google Gemini 1.5** — full code generation (backend + frontend + docker + DB)
- **GitHub Integration** — auto-creates repos and pushes code to `github.com/elitsuri`
- **RTL/LTR support** — English and Hebrew project generation
- **Fallback mode** — works even without API keys (uses built-in templates)

---

## 📁 Project Structure

```
ai_project_factory/
├── main.py                    ← Entry point
├── requirements.txt
├── .env.example
│
├── config/
│   └── settings.py            ← Centralized config (env vars)
│
├── utils/
│   ├── logger.py              ← Thread-safe logger with callbacks
│   └── helpers.py             ← Slugify, retry, helpers
│
├── agents/
│   ├── base_agent.py          ← Abstract agent base class
│   ├── idea_agent.py          ← Generates unique project ideas
│   ├── prompt_agent.py        ← OpenAI: builds detailed spec
│   ├── code_agent.py          ← Google Gemini: generates full code
│   ├── enhancement_agent.py   ← Cleans and enhances generated code
│   ├── project_agent.py       ← Writes project files to disk
│   └── github_agent.py        ← Creates repo & pushes to GitHub
│
├── core/
│   ├── agent_controller.py    ← Orchestrates the full pipeline
│   └── loop_engine.py         ← Infinite loop with threading
│
├── gui/
│   ├── main_window.py         ← Main QMainWindow
│   ├── styles.py              ← Full dark theme stylesheet
│   └── widgets/
│       ├── dashboard_tab.py   ← Control panel + stats + pipeline view
│       ├── stat_card.py       ← Animated metric card
│       ├── agent_panel.py     ← Per-agent status rows
│       ├── pipeline_progress.py ← Step-by-step progress bar
│       ├── log_widget.py      ← Color-coded real-time log viewer
│       ├── projects_table.py  ← Generated projects list
│       └── settings_panel.py  ← API keys + runtime config
│
└── output_projects/           ← Generated projects saved here
```

---

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API keys

```bash
cp .env.example .env
```

Edit `.env`:

```env
OPENAI_API_KEY=sk-your-openai-key
GOOGLE_API_KEY=your-google-ai-studio-key
GITHUB_TOKEN=ghp_your-github-token
GITHUB_USERNAME=elitsuri
LOOP_DELAY=30
```

### 3. Launch

```bash
python main.py
```

---

## 🔑 API Keys Setup

| Key | Where to get | Used for |
|-----|-------------|----------|
| `OPENAI_API_KEY` | [platform.openai.com](https://platform.openai.com) | GPT-4o-mini prompt generation |
| `GOOGLE_API_KEY` | [aistudio.google.com](https://aistudio.google.com) | Gemini 1.5 code generation |
| `GITHUB_TOKEN` | GitHub → Settings → Developer Settings → PAT | Repo creation & push |

GitHub token needs **`repo`** scope (full control of private repositories).

---

## 🖥️ GUI Guide

### Dashboard Tab
- **Start Loop** — begins infinite project generation
- **Stop** — safely halts the loop after current pipeline finishes
- **Pause / Resume** — suspends between runs
- **Run Once** — generate one project immediately
- **Delay** — seconds between cycles (5–3600)
- **Lang** — English or Hebrew project descriptions

### Projects Tab
- Live table of all generated projects
- Click **🔗 Open** to view the GitHub repository

### Logs Tab
- Color-coded real-time logs
- Filter by level: DEBUG / INFO / SUCCESS / WARNING / ERROR
- Auto-scroll toggle

### Settings Tab
- Enter and save API keys at runtime (no restart needed)
- Toggle auto-push to GitHub
- Toggle private repositories

---

## ⚙️ Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | — | OpenAI API key |
| `GOOGLE_API_KEY` | — | Google AI Studio key |
| `GITHUB_TOKEN` | — | GitHub PAT with repo scope |
| `GITHUB_USERNAME` | `elitsuri` | GitHub username |
| `LOOP_DELAY` | `30` | Seconds between runs |
| `OUTPUT_DIR` | `./output_projects` | Local output directory |
| `DEFAULT_LANGUAGE` | `en` | `en` or `he` |
| `MAX_RETRIES` | `3` | API retry attempts |

---

## 🏗️ Generated Project Structure

Every generated project contains:

```
project-name/
├── backend/
│   ├── main.py          (FastAPI app + all routes)
│   ├── models.py        (SQLAlchemy ORM)
│   ├── schemas.py       (Pydantic schemas)
│   ├── database.py      (DB session management)
│   ├── auth.py          (JWT authentication)
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── database/
│   └── init.sql
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── README.md
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## 🔄 Pipeline

```
while running:
    IdeaAgent      → generates unique project concept
    PromptAgent    → OpenAI: builds architectural spec
    CodeAgent      → Gemini: generates all code files
    EnhancementAgent → cleans, validates, adds .gitignore
    ProjectAgent   → writes files to output_projects/
    GitHubAgent    → creates repo, commits, pushes
    sleep(delay)
```

---

## 📄 License

MIT — built by [elitsuri](https://github.com/elitsuri)
