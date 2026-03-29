"""
agents/code_agent.py
Uses Google Gemini (AI Studio) to generate complete project code.
"""
import json
import re
from dataclasses import dataclass, field
from .base_agent import BaseAgent
from .prompt_agent import DetailedPrompt
from config.settings import settings
from utils.helpers import retry
from utils.logger import logger


@dataclass
class GeneratedCode:
    project_name: str
    files: dict[str, str] = field(default_factory=dict)
    # files = { "relative/path/file.py": "content", ... }


class CodeAgent(BaseAgent):
    """Generates complete project code using Google Gemini."""

    SYSTEM_INSTRUCTION = """You are a senior full-stack engineer. Generate complete, production-ready code.
Rules:
- Every file must be complete and functional
- No TODO comments, no placeholder code
- Include proper error handling
- Follow best practices for each language/framework
- Output ONLY a valid JSON object with this structure:
{
  "files": {
    "relative/path/filename.ext": "complete file content here",
    ...
  }
}"""

    def __init__(self):
        super().__init__("CodeAgent")
        self._model = None

    def _get_model(self):
        if self._model is None:
            import google.generativeai as genai
            genai.configure(api_key=settings.GOOGLE_API_KEY)
            self._model = genai.GenerativeModel(
                model_name="gemini-1.5-flash",
                system_instruction=self.SYSTEM_INSTRUCTION,
            )
        return self._model

    def _build_code_prompt(self, prompt: DetailedPrompt) -> str:
        return f"""Generate a complete, production-ready project for: {prompt.project_name}

Description: {prompt.description}
Architecture: {prompt.architecture}
Backend: {prompt.backend_spec}
Frontend: {prompt.frontend_spec}
Database: {prompt.database_spec}
API Endpoints: {prompt.api_endpoints}
Models: {prompt.models}
Key Features: {', '.join(prompt.features)}

Generate these files with complete, working code:

backend/
  main.py           - FastAPI app with all routes
  models.py         - SQLAlchemy models
  schemas.py        - Pydantic schemas
  database.py       - DB connection and session
  auth.py           - JWT authentication
  requirements.txt  - Python dependencies

frontend/
  index.html        - Main HTML entry point
  app.js            - Main React/JS application
  styles.css        - Complete styling

database/
  init.sql          - Database initialization SQL
  migrations.sql    - Schema migrations

docker/
  Dockerfile        - Multi-stage Docker build
  docker-compose.yml - Full stack compose file

README.md           - Project documentation with setup instructions
requirements.txt    - Root requirements
.env.example        - Environment variables template

Produce COMPLETE code for every file. Output only JSON."""

    @retry(max_attempts=3, delay=10.0, exceptions=(Exception,))
    def run(self, prompt: DetailedPrompt) -> GeneratedCode:
        """Generate code using Google Gemini."""
        logger.info(f"Generating code for: {prompt.project_name}", source=self.name)

        model = self._get_model()
        response = model.generate_content(
            self._build_code_prompt(prompt),
            generation_config={
                "temperature": 0.4,
                "max_output_tokens": 8192,
                "response_mime_type": "application/json",
            },
        )

        content = response.text.strip()
        # Strip markdown fences if present
        content = re.sub(r"^```json\s*", "", content)
        content = re.sub(r"\s*```$", "", content)

        data = json.loads(content)
        files = data.get("files", {})

        code = GeneratedCode(project_name=prompt.project_name, files=files)
        logger.success(f"Generated {len(files)} files for: {prompt.project_name}", source=self.name)
        return code

    def _generate_fallback_code(self, prompt: DetailedPrompt) -> GeneratedCode:
        """Generate basic project structure without AI."""
        logger.warning("Using fallback code generation", source=self.name)
        name = prompt.project_name
        slug = name.lower().replace(" ", "_")

        files = {
            "backend/main.py": self._template_fastapi(prompt),
            "backend/models.py": self._template_models(prompt),
            "backend/schemas.py": self._template_schemas(prompt),
            "backend/database.py": self._template_database(),
            "backend/auth.py": self._template_auth(),
            "backend/requirements.txt": (
                "fastapi>=0.110.0\nuvicorn[standard]>=0.27.0\n"
                "sqlalchemy>=2.0.0\nalembic>=1.13.0\n"
                "pydantic>=2.6.0\npydantic-settings>=2.2.0\n"
                "python-jose[cryptography]>=3.3.0\n"
                "passlib[bcrypt]>=1.7.4\npsycopg2-binary>=2.9.9\n"
                "python-multipart>=0.0.9\n"
            ),
            "frontend/index.html": self._template_html(prompt),
            "frontend/app.js": self._template_js(prompt),
            "frontend/styles.css": self._template_css(),
            "database/init.sql": self._template_sql(prompt),
            "docker/Dockerfile": self._template_dockerfile(),
            "docker/docker-compose.yml": self._template_compose(prompt),
            "README.md": self._template_readme(prompt),
            "requirements.txt": "fastapi\nuvicorn\nsqlalchemy\npsycopg2-binary\npython-dotenv\n",
            ".env.example": (
                "DATABASE_URL=postgresql://user:password@localhost:5432/dbname\n"
                "SECRET_KEY=your-secret-key-here\n"
                "ACCESS_TOKEN_EXPIRE_MINUTES=30\n"
                "ENVIRONMENT=development\n"
            ),
        }
        return GeneratedCode(project_name=prompt.project_name, files=files)

    def safe_run(self, prompt: DetailedPrompt):
        if not settings.GOOGLE_API_KEY:
            code = self._generate_fallback_code(prompt)
            self.run_count += 1
            self.success_count += 1
            return True, code
        ok, result = super().safe_run(prompt)
        if not ok:
            code = self._generate_fallback_code(prompt)
            return True, code
        return ok, result

    # ─── Templates ──────────────────────────────────────────────────────────

    def _template_fastapi(self, p: DetailedPrompt) -> str:
        return f'''"""
{p.project_name} - Backend API
{p.description}
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List

from database import get_db, engine
from models import Base, User, Item
from schemas import UserCreate, UserResponse, ItemCreate, ItemResponse, Token
from auth import (
    get_password_hash, verify_password,
    create_access_token, get_current_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="{p.project_name}",
    description="{p.description}",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {{"status": "healthy", "service": "{p.project_name}"}}


@app.post("/api/v1/auth/register", response_model=UserResponse, status_code=201)
def register(user_data: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed = get_password_hash(user_data.password)
    user = User(email=user_data.email, hashed_password=hashed, full_name=user_data.full_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/api/v1/auth/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={{"WWW-Authenticate": "Bearer"}},
        )
    token = create_access_token(
        data={{"sub": user.email}},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return {{"access_token": token, "token_type": "bearer"}}


@app.get("/api/v1/users/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@app.get("/api/v1/items", response_model=List[ItemResponse])
def list_items(skip: int = 0, limit: int = 20, db: Session = Depends(get_db),
               current_user: User = Depends(get_current_user)):
    items = db.query(Item).filter(Item.owner_id == current_user.id).offset(skip).limit(limit).all()
    return items


@app.post("/api/v1/items", response_model=ItemResponse, status_code=201)
def create_item(item_data: ItemCreate, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    item = Item(**item_data.model_dump(), owner_id=current_user.id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@app.get("/api/v1/items/{{item_id}}", response_model=ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db),
             current_user: User = Depends(get_current_user)):
    item = db.query(Item).filter(Item.id == item_id, Item.owner_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.put("/api/v1/items/{{item_id}}", response_model=ItemResponse)
def update_item(item_id: int, item_data: ItemCreate, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    item = db.query(Item).filter(Item.id == item_id, Item.owner_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    for field, value in item_data.model_dump().items():
        setattr(item, field, value)
    db.commit()
    db.refresh(item)
    return item


@app.delete("/api/v1/items/{{item_id}}", status_code=204)
def delete_item(item_id: int, db: Session = Depends(get_db),
                current_user: User = Depends(get_current_user)):
    item = db.query(Item).filter(Item.id == item_id, Item.owner_id == current_user.id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
'''

    def _template_models(self, p: DetailedPrompt) -> str:
        return '''"""SQLAlchemy ORM Models"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    items = relationship("Item", back_populates="owner", cascade="all, delete-orphan")


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="items")
'''

    def _template_schemas(self, p: DetailedPrompt) -> str:
        return '''"""Pydantic Schemas"""
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class UserBase(BaseModel):
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ItemBase(BaseModel):
    title: str
    description: Optional[str] = None


class ItemCreate(ItemBase):
    pass


class ItemResponse(ItemBase):
    id: int
    is_active: bool
    owner_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None
'''

    def _template_database(self) -> str:
        return '''"""Database connection and session management"""
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
'''

    def _template_auth(self) -> str:
        return '''"""JWT Authentication utilities"""
import os
from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db

SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    from models import User
    from schemas import TokenData
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
        token_data = TokenData(email=email)
    except JWTError:
        raise credentials_exception
    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise credentials_exception
    return user
'''

    def _template_html(self, p: DetailedPrompt) -> str:
        return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{p.project_name}</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div id="app">
        <header class="app-header">
            <div class="container">
                <h1 class="logo">{p.project_name}</h1>
                <nav class="nav" id="nav">
                    <button class="btn btn-secondary" id="loginBtn">Login</button>
                    <button class="btn btn-primary" id="registerBtn">Register</button>
                </nav>
            </div>
        </header>
        <main class="main-content" id="mainContent">
            <section class="hero">
                <h2>{p.project_name}</h2>
                <p>{p.description}</p>
                <button class="btn btn-primary btn-lg" id="getStartedBtn">Get Started</button>
            </section>
        </main>
    </div>
    <div id="modal" class="modal hidden">
        <div class="modal-overlay" id="modalOverlay"></div>
        <div class="modal-content">
            <button class="modal-close" id="modalClose">&times;</button>
            <div id="modalBody"></div>
        </div>
    </div>
    <script src="app.js"></script>
</body>
</html>'''

    def _template_js(self, p: DetailedPrompt) -> str:
        return f'''/**
 * {p.project_name} - Frontend Application
 * {p.description}
 */

const API_BASE = "http://localhost:8000/api/v1";

class ApiClient {{
    constructor() {{
        this.token = localStorage.getItem("access_token");
    }}

    async request(method, path, data = null) {{
        const headers = {{ "Content-Type": "application/json" }};
        if (this.token) headers["Authorization"] = `Bearer ${{this.token}}`;
        const res = await fetch(`${{API_BASE}}${{path}}`, {{
            method,
            headers,
            body: data ? JSON.stringify(data) : null,
        }});
        if (!res.ok) {{
            const err = await res.json().catch(() => ({{ detail: "Unknown error" }}));
            throw new Error(err.detail || "Request failed");
        }}
        if (res.status === 204) return null;
        return res.json();
    }}

    async login(email, password) {{
        const form = new URLSearchParams({{ username: email, password }});
        const res = await fetch(`${{API_BASE}}/auth/login`, {{
            method: "POST",
            headers: {{ "Content-Type": "application/x-www-form-urlencoded" }},
            body: form,
        }});
        if (!res.ok) throw new Error("Invalid credentials");
        const data = await res.json();
        this.token = data.access_token;
        localStorage.setItem("access_token", this.token);
        return data;
    }}

    async register(email, password, fullName) {{
        return this.request("POST", "/auth/register", {{ email, password, full_name: fullName }});
    }}

    async getItems() {{ return this.request("GET", "/items"); }}
    async createItem(title, description) {{ return this.request("POST", "/items", {{ title, description }}); }}
    async deleteItem(id) {{ return this.request("DELETE", `/items/${{id}}`); }}

    logout() {{
        this.token = null;
        localStorage.removeItem("access_token");
    }}
}}

const api = new ApiClient();

function showModal(content) {{
    document.getElementById("modalBody").innerHTML = content;
    document.getElementById("modal").classList.remove("hidden");
}}

function hideModal() {{
    document.getElementById("modal").classList.add("hidden");
}}

function showLoginForm() {{
    showModal(`
        <h2>Login</h2>
        <form id="loginForm">
            <div class="form-group">
                <label>Email</label>
                <input type="email" id="loginEmail" required placeholder="your@email.com">
            </div>
            <div class="form-group">
                <label>Password</label>
                <input type="password" id="loginPassword" required>
            </div>
            <div id="loginError" class="error hidden"></div>
            <button type="submit" class="btn btn-primary w-full">Login</button>
        </form>
    `);
    document.getElementById("loginForm").addEventListener("submit", async (e) => {{
        e.preventDefault();
        try {{
            await api.login(
                document.getElementById("loginEmail").value,
                document.getElementById("loginPassword").value
            );
            hideModal();
            renderDashboard();
        }} catch (err) {{
            document.getElementById("loginError").textContent = err.message;
            document.getElementById("loginError").classList.remove("hidden");
        }}
    }});
}}

function renderDashboard() {{
    document.getElementById("nav").innerHTML = `
        <span class="nav-user">Welcome!</span>
        <button class="btn btn-secondary" id="logoutBtn">Logout</button>
        <button class="btn btn-primary" id="addItemBtn">+ Add Item</button>
    `;
    document.getElementById("logoutBtn").addEventListener("click", () => {{
        api.logout();
        location.reload();
    }});
    document.getElementById("addItemBtn").addEventListener("click", showAddItemForm);
    loadItems();
}}

async function loadItems() {{
    try {{
        const items = await api.getItems();
        const main = document.getElementById("mainContent");
        main.innerHTML = `
            <div class="container">
                <h2>Your Items</h2>
                <div class="items-grid" id="itemsGrid">
                    ${{items.length === 0 ? '<p class="empty-state">No items yet. Create your first one!</p>' :
                        items.map(item => `
                            <div class="item-card" data-id="${{item.id}}">
                                <h3>${{item.title}}</h3>
                                <p>${{item.description || "No description"}}</p>
                                <button class="btn btn-danger btn-sm delete-btn" data-id="${{item.id}}">Delete</button>
                            </div>
                        `).join("")
                    }}
                </div>
            </div>
        `;
        document.querySelectorAll(".delete-btn").forEach(btn => {{
            btn.addEventListener("click", async (e) => {{
                const id = e.target.dataset.id;
                await api.deleteItem(id);
                loadItems();
            }});
        }});
    }} catch (err) {{
        console.error("Failed to load items:", err);
    }}
}}

function showAddItemForm() {{
    showModal(`
        <h2>Add New Item</h2>
        <form id="addItemForm">
            <div class="form-group">
                <label>Title</label>
                <input type="text" id="itemTitle" required placeholder="Item title">
            </div>
            <div class="form-group">
                <label>Description</label>
                <textarea id="itemDesc" rows="3" placeholder="Optional description"></textarea>
            </div>
            <button type="submit" class="btn btn-primary w-full">Create Item</button>
        </form>
    `);
    document.getElementById("addItemForm").addEventListener("submit", async (e) => {{
        e.preventDefault();
        await api.createItem(
            document.getElementById("itemTitle").value,
            document.getElementById("itemDesc").value
        );
        hideModal();
        loadItems();
    }});
}}

// Init
document.getElementById("loginBtn")?.addEventListener("click", showLoginForm);
document.getElementById("registerBtn")?.addEventListener("click", () => {{
    showModal(`
        <h2>Create Account</h2>
        <form id="regForm">
            <div class="form-group"><label>Full Name</label>
                <input type="text" id="regName" placeholder="Your name"></div>
            <div class="form-group"><label>Email</label>
                <input type="email" id="regEmail" required></div>
            <div class="form-group"><label>Password</label>
                <input type="password" id="regPass" required></div>
            <div id="regError" class="error hidden"></div>
            <button type="submit" class="btn btn-primary w-full">Register</button>
        </form>
    `);
    document.getElementById("regForm").addEventListener("submit", async (e) => {{
        e.preventDefault();
        try {{
            await api.register(
                document.getElementById("regEmail").value,
                document.getElementById("regPass").value,
                document.getElementById("regName").value,
            );
            await api.login(
                document.getElementById("regEmail").value,
                document.getElementById("regPass").value,
            );
            hideModal();
            renderDashboard();
        }} catch (err) {{
            document.getElementById("regError").textContent = err.message;
            document.getElementById("regError").classList.remove("hidden");
        }}
    }});
}});
document.getElementById("getStartedBtn")?.addEventListener("click", showLoginForm);
document.getElementById("modalClose")?.addEventListener("click", hideModal);
document.getElementById("modalOverlay")?.addEventListener("click", hideModal);

if (api.token) renderDashboard();
'''

    def _template_css(self) -> str:
        return '''/* Base Styles */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
:root {
    --primary: #6366f1; --primary-dark: #4f46e5;
    --secondary: #64748b; --danger: #ef4444;
    --bg: #0f172a; --surface: #1e293b; --surface-2: #334155;
    --text: #f1f5f9; --text-muted: #94a3b8;
    --border: #334155; --radius: 8px;
}
body { font-family: 'Segoe UI', system-ui, sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
.container { max-width: 1200px; margin: 0 auto; padding: 0 1.5rem; }
/* Header */
.app-header { background: var(--surface); border-bottom: 1px solid var(--border); padding: 1rem 0; position: sticky; top: 0; z-index: 100; }
.app-header .container { display: flex; align-items: center; justify-content: space-between; }
.logo { font-size: 1.5rem; font-weight: 700; color: var(--primary); }
.nav { display: flex; gap: 0.75rem; align-items: center; }
/* Buttons */
.btn { padding: 0.5rem 1.25rem; border: none; border-radius: var(--radius); cursor: pointer; font-size: 0.9rem; font-weight: 500; transition: all 0.2s; }
.btn-primary { background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-dark); }
.btn-secondary { background: var(--surface-2); color: var(--text); }
.btn-secondary:hover { background: #475569; }
.btn-danger { background: var(--danger); color: #fff; }
.btn-lg { padding: 0.75rem 2rem; font-size: 1.1rem; }
.btn-sm { padding: 0.3rem 0.75rem; font-size: 0.8rem; }
.w-full { width: 100%; }
/* Hero */
.hero { text-align: center; padding: 5rem 1.5rem; }
.hero h2 { font-size: 3rem; font-weight: 800; margin-bottom: 1rem; background: linear-gradient(135deg, var(--primary), #a78bfa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.hero p { font-size: 1.25rem; color: var(--text-muted); max-width: 600px; margin: 0 auto 2rem; }
/* Items Grid */
.items-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 1.5rem; margin-top: 1.5rem; }
.item-card { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.5rem; }
.item-card h3 { margin-bottom: 0.5rem; font-size: 1.1rem; }
.item-card p { color: var(--text-muted); font-size: 0.9rem; margin-bottom: 1rem; }
.empty-state { color: var(--text-muted); text-align: center; padding: 3rem; }
/* Modal */
.modal { position: fixed; inset: 0; z-index: 1000; display: flex; align-items: center; justify-content: center; }
.modal.hidden { display: none; }
.modal-overlay { position: absolute; inset: 0; background: rgba(0,0,0,0.7); }
.modal-content { position: relative; background: var(--surface); border-radius: 12px; padding: 2rem; width: 100%; max-width: 440px; border: 1px solid var(--border); }
.modal-close { position: absolute; top: 1rem; right: 1rem; background: none; border: none; color: var(--text-muted); font-size: 1.5rem; cursor: pointer; }
/* Forms */
.form-group { margin-bottom: 1rem; }
.form-group label { display: block; margin-bottom: 0.4rem; font-size: 0.9rem; color: var(--text-muted); }
.form-group input, .form-group textarea { width: 100%; padding: 0.6rem 0.9rem; background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); color: var(--text); font-size: 0.95rem; }
.form-group input:focus, .form-group textarea:focus { outline: none; border-color: var(--primary); }
.error { color: var(--danger); font-size: 0.85rem; padding: 0.5rem; margin-bottom: 0.75rem; }
.hidden { display: none !important; }
h2 { margin-bottom: 1.5rem; }
.main-content .container { padding-top: 2rem; }
.nav-user { color: var(--text-muted); font-size: 0.9rem; }
'''

    def _template_sql(self, p: DetailedPrompt) -> str:
        return f'''-- {p.project_name} Database Schema
-- Generated automatically

CREATE DATABASE IF NOT EXISTS app_db;
USE app_db;

CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    owner_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP
);

CREATE INDEX idx_items_owner ON items(owner_id);
CREATE INDEX idx_users_email ON users(email);
'''

    def _template_dockerfile(self) -> str:
        return '''# Multi-stage Dockerfile
FROM python:3.11-slim AS base
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

FROM base AS deps
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM deps AS production
COPY . .
EXPOSE 8000
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
'''

    def _template_compose(self, p: DetailedPrompt) -> str:
        slug = p.project_name.lower().replace(" ", "_")
        return f'''version: "3.9"

services:
  backend:
    build:
      context: ../backend
      dockerfile: ../docker/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://appuser:apppass@db:5432/{slug}_db
      - SECRET_KEY=${{SECRET_KEY:-change-me}}
      - ACCESS_TOKEN_EXPIRE_MINUTES=30
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_USER: appuser
      POSTGRES_PASSWORD: apppass
      POSTGRES_DB: {slug}_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ../database/init.sql:/docker-entrypoint-initdb.d/init.sql
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U appuser -d {slug}_db"]
      interval: 5s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ../frontend:/usr/share/nginx/html:ro
    depends_on:
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
'''

    def _template_readme(self, p: DetailedPrompt) -> str:
        features_list = "\n".join(f"- {f}" for f in p.features) if p.features else "- Full REST API\n- JWT Authentication\n- Docker support"
        return f'''# {p.project_name}

> {p.description}

## ✨ Features
{features_list}

## 🏗️ Architecture
{p.architecture}

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL (or use Docker)

### Setup

```bash
# Clone the repository
git clone https://github.com/{settings.GITHUB_USERNAME}/{p.project_name.lower().replace(" ", "-")}
cd {p.project_name.lower().replace(" ", "-")}

# Copy environment variables
cp .env.example .env
# Edit .env with your configuration

# Using Docker (recommended)
cd docker
docker-compose up -d

# Or run locally
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### API Documentation
Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 📁 Project Structure

```
{p.project_name.lower().replace(" ", "-")}/
├── backend/          # FastAPI backend
│   ├── main.py       # App entry point & routes
│   ├── models.py     # SQLAlchemy ORM models
│   ├── schemas.py    # Pydantic schemas
│   ├── database.py   # DB connection
│   └── auth.py       # JWT authentication
├── frontend/         # Web frontend
│   ├── index.html
│   ├── app.js
│   └── styles.css
├── database/         # SQL scripts
├── docker/           # Docker configuration
└── README.md
```

## 🔑 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | sqlite:///./app.db |
| `SECRET_KEY` | JWT signing secret | (required) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry | 30 |

## 📄 License

MIT License — feel free to use and modify.

---
*Generated by AI Project Factory — [github.com/{settings.GITHUB_USERNAME}](https://github.com/{settings.GITHUB_USERNAME})*
'''
