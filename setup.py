"""
setup.py — optional package installation
"""
from setuptools import setup, find_packages

setup(
    name="ai-project-factory",
    version="1.0.0",
    description="Autonomous AI project generation & GitHub deployment system",
    author="elitsuri",
    author_email="zelitesuri@gmail.com",
    url="https://github.com/elitsuri/ai-project-factory",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=[
        "PySide6>=6.6.0",
        "openai>=1.14.0",
        "google-generativeai>=0.5.0",
        "PyGithub>=2.2.0",
        "python-dotenv>=1.0.0",
        "requests>=2.31.0",
        "GitPython>=3.1.40",
    ],
    entry_points={
        "console_scripts": [
            "ai-factory=main:main",
        ],
    },
    classifiers=[
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Environment :: X11 Applications :: Qt",
    ],
)
