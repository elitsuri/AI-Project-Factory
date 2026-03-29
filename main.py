"""
main.py
AI Project Factory — Application Entry Point
Run with: python main.py
"""
import sys
import os
from pathlib import Path


def check_dependencies():
    """Check critical dependencies before launching GUI."""
    missing = []
    try:
        import PySide6
    except ImportError:
        missing.append("PySide6  →  pip install PySide6")

    if missing:
        print("=" * 60)
        print("MISSING DEPENDENCIES")
        print("=" * 60)
        for m in missing:
            print(f"  ✗  {m}")
        print("\nInstall with:")
        print("  pip install -r requirements.txt")
        print("=" * 60)
        sys.exit(1)


def ensure_env():
    """Create .env from .env.example if .env doesn't exist."""
    env_path = Path(".env")
    example_path = Path(".env.example")
    if not env_path.exists() and example_path.exists():
        import shutil
        shutil.copy(example_path, env_path)
        print("Created .env from .env.example — please edit it with your API keys.")


def ensure_output_dir():
    """Create output directory if it doesn't exist."""
    from config.settings import settings
    settings.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    check_dependencies()
    ensure_env()

    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QFont

    # Enable high DPI
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("AI Project Factory")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("elitsuri")

    # Global font
    font = QFont("Segoe UI", 10)
    font.setHintingPreference(QFont.HintingPreference.PreferFullHinting)
    app.setFont(font)

    ensure_output_dir()

    from gui.main_window import MainWindow
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
