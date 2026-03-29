"""
agents/idea_agent.py
Generates unique, non-duplicate project ideas across multiple domains.
"""
import random
from dataclasses import dataclass
from .base_agent import BaseAgent
from utils.logger import logger


@dataclass
class ProjectIdea:
    title: str
    description: str
    category: str
    tech_stack: list[str]
    complexity: str  # simple / medium / complex
    language: str    # en / he


class IdeaAgent(BaseAgent):
    """Generates diverse, unique project ideas with no duplicates."""

    CATEGORIES = [
        "web_app", "mobile_backend", "api_service", "automation_tool",
        "data_pipeline", "dashboard", "cli_tool", "saas_platform",
        "e_commerce", "ai_tool", "iot_backend", "blockchain_util",
        "developer_tool", "health_tech", "fintech", "edu_tech",
    ]

    TECH_STACKS = {
        "web_app":        ["FastAPI", "React", "PostgreSQL", "Redis"],
        "mobile_backend": ["FastAPI", "MongoDB", "Firebase", "JWT"],
        "api_service":    ["FastAPI", "SQLAlchemy", "Pydantic", "Docker"],
        "automation_tool":["Python", "Celery", "Redis", "SQLite"],
        "data_pipeline":  ["Python", "Pandas", "Airflow", "PostgreSQL"],
        "dashboard":      ["FastAPI", "React", "Chart.js", "PostgreSQL"],
        "cli_tool":       ["Python", "Click", "Rich", "SQLite"],
        "saas_platform":  ["FastAPI", "React", "Stripe", "PostgreSQL"],
        "e_commerce":     ["FastAPI", "React", "Stripe", "PostgreSQL"],
        "ai_tool":        ["FastAPI", "OpenAI", "LangChain", "ChromaDB"],
        "iot_backend":    ["FastAPI", "MQTT", "InfluxDB", "Grafana"],
        "blockchain_util":["Python", "Web3.py", "FastAPI", "PostgreSQL"],
        "developer_tool": ["Python", "FastAPI", "Docker", "PostgreSQL"],
        "health_tech":    ["FastAPI", "React", "PostgreSQL", "HL7-FHIR"],
        "fintech":        ["FastAPI", "React", "PostgreSQL", "Stripe"],
        "edu_tech":       ["FastAPI", "React", "PostgreSQL", "WebRTC"],
    }

    IDEAS_EN = {
        "web_app": [
            ("TaskFlow Pro", "A project management app with Kanban boards, Gantt charts, and team collaboration"),
            ("RecipeVault", "A recipe management platform with meal planning, shopping lists, and nutrition tracking"),
            ("EventSphere", "An event management platform with ticketing, RSVPs, and live streaming integration"),
            ("SkillBridge", "A peer-to-peer skill exchange marketplace with video sessions and payment processing"),
            ("PropertyPulse", "A real estate listing platform with virtual tours, mortgage calculator, and agent matching"),
            ("FreelanceHub", "A freelancer marketplace with project bidding, milestones, and escrow payments"),
            ("PetCareConnect", "A pet services platform connecting owners with vets, groomers, and dog walkers"),
            ("FoodCourt Online", "A multi-restaurant food ordering system with real-time tracking"),
            ("GreenTrack", "An environmental impact tracker for businesses with carbon footprint analytics"),
            ("MentorMatch", "A mentorship platform matching students with industry professionals"),
        ],
        "api_service": [
            ("GeoInsights API", "A geolocation intelligence API providing demographics, weather, and business data"),
            ("TextAnalytics API", "NLP service for sentiment analysis, entity extraction, and summarization"),
            ("PaymentGateway API", "Unified payment processing API supporting multiple payment methods"),
            ("NotificationHub API", "Multi-channel notification service for email, SMS, push, and webhooks"),
            ("AuthGuard API", "Enterprise authentication service with OAuth2, MFA, and SSO support"),
            ("MediaProcessor API", "Cloud media processing API for image, video, and audio transformations"),
            ("PricingSmart API", "Dynamic pricing engine API for e-commerce and SaaS platforms"),
            ("TranslateFlow API", "Real-time translation API with 50+ languages and domain-specific models"),
            ("SearchEngine API", "Full-text and semantic search API with faceting and relevance tuning"),
            ("DataValidator API", "Schema validation and data quality API for ETL pipelines"),
        ],
        "saas_platform": [
            ("CRMaster", "A CRM platform with pipeline management, email sequences, and analytics"),
            ("InvoicePilot", "An invoicing and accounting SaaS with recurring billing and tax management"),
            ("SupportDesk", "A customer support platform with ticketing, live chat, and knowledge base"),
            ("AnalyticsBoardroom", "A business intelligence SaaS with drag-and-drop dashboards"),
            ("HRNexus", "An HR management platform with payroll, leave tracking, and performance reviews"),
            ("InventoryMaster", "A warehouse and inventory management SaaS with barcode scanning"),
            ("LMS CloudLearn", "A learning management system with courses, quizzes, and certificates"),
            ("ContractVault", "A contract management platform with e-signatures and approval workflows"),
        ],
        "automation_tool": [
            ("DataScraper Pro", "A web scraping automation tool with scheduling, proxies, and data export"),
            ("EmailCampaigner", "An email marketing automation tool with A/B testing and analytics"),
            ("SocialAutoBot", "A social media scheduling and automation tool for multiple platforms"),
            ("BackupGuardian", "An automated backup solution for databases and file systems"),
            ("MonitorWatcher", "A system monitoring and alerting tool with PagerDuty integration"),
            ("CodeDeployer", "A CI/CD automation tool with staging environments and rollback support"),
            ("ReportGenerator", "An automated report generation tool with PDF, Excel, and email delivery"),
            ("DataMigrator", "A database migration and synchronization automation tool"),
        ],
        "ai_tool": [
            ("DocuMind AI", "An AI document analysis tool for contracts, invoices, and legal documents"),
            ("CodeReview AI", "An AI-powered code review assistant with security and performance insights"),
            ("ChatbotBuilder", "A no-code chatbot builder with NLP training and multi-channel deployment"),
            ("ImageTagAI", "An AI image classification and tagging service for media libraries"),
            ("VoiceAssistant SDK", "A voice assistant framework with wake word detection and intent recognition"),
            ("FraudDetect AI", "An AI fraud detection system for financial transactions"),
            ("ContentGenAI", "An AI content generation platform for blogs, social media, and ads"),
            ("PredictAnalytics", "A machine learning platform for predictive analytics with AutoML"),
        ],
    }

    IDEAS_HE = {
        "web_app": [
            ("מנהל משימות חכם", "פלטפורמה לניהול פרויקטים עם לוחות קנבן, ניתוח נתונים ושיתוף צוות"),
            ("ארגז הכלים הדיגיטלי", "פלטפורמת SaaS לניהול עסק קטן עם חשבוניות, לקוחות ומלאי"),
            ("פורטל ההשכלה", "מערכת LMS להוראה מקוונת עם שיעורים, בחנים ואישורים"),
            ("שוק הפרילנסרים", "פלטפורמת מכרזים לפרילנסרים עם תשלומים ואבני דרך"),
            ("מערכת ניהול מסעדה", "פתרון לניהול הזמנות, תפריטים וניהול עובדים"),
        ],
        "api_service": [
            ("API ניתוח טקסט עברי", "שירות NLP לעברית עם ניתוח סנטימנט, חילוץ ישויות ותרגום"),
            ("API ניהול זהויות", "שירות אוטנטיקציה עם OAuth2, MFA ו-SSO"),
            ("API עיבוד תשלומים", "ממשק אחיד לעיבוד תשלומים עם כל הספקים המובילים"),
        ],
    }

    def __init__(self):
        super().__init__("IdeaAgent")
        self._used_titles: set[str] = set()

    def run(self, language: str = "en", category: str = None) -> ProjectIdea:
        """Generate a unique project idea."""
        lang = language if language in ("en", "he") else "en"
        cat = category or random.choice(self.CATEGORIES)

        # Select idea pool
        pool = self.IDEAS_EN if lang == "en" else self.IDEAS_HE
        available_cats = list(pool.keys())
        if cat not in available_cats:
            cat = random.choice(available_cats)

        ideas = pool[cat]

        # Find unused idea
        attempts = 0
        while attempts < 20:
            title, description = random.choice(ideas)
            suffix_needed = title in self._used_titles
            if suffix_needed:
                import time
                title = f"{title} v{int(time.time()) % 1000}"
            if title not in self._used_titles:
                self._used_titles.add(title)
                complexity = random.choice(["medium", "complex", "simple"])
                tech_stack = self.TECH_STACKS.get(cat, ["Python", "FastAPI", "PostgreSQL"])
                logger.info(f"Generated idea: '{title}' [{cat}]", source=self.name)
                return ProjectIdea(
                    title=title,
                    description=description,
                    category=cat,
                    tech_stack=tech_stack,
                    complexity=complexity,
                    language=lang,
                )
            attempts += 1

        # Fallback: generate a unique numbered title
        base = random.choice(list(pool.values()))
        title, description = random.choice(base)
        import time as t
        unique_title = f"{title}-{int(t.time()) % 9999}"
        self._used_titles.add(unique_title)
        return ProjectIdea(
            title=unique_title,
            description=description,
            category=cat,
            tech_stack=self.TECH_STACKS.get(cat, ["Python"]),
            complexity="medium",
            language=lang,
        )
