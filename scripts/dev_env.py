#!/usr/bin/env python3
"""
Developer onboarding and unified local workflow for SmartAIPlatform.
- Sets up Python virtual environment and installs dependencies
- Runs all checks, tests, and linting
- Provides actionable feedback and troubleshooting tips
"""
import os
import sys
import subprocess
from pathlib import Path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from scripts.central_logger import get_logger

def run(cmd, desc=None, check=True):
    logger = get_logger()
    logger.info(f"\n[dev_env] {desc or 'Running'}: {cmd}")
    result = subprocess.run(cmd, shell=True)
    if check and result.returncode != 0:
        logger.error(f"[dev_env] Step failed: {cmd}")
        sys.exit(result.returncode)


def main():
    logger = get_logger()
    # 1. Setup venv
    venv_dir = Path('.venv')
    if not venv_dir.exists():
        run('python3 -m venv .venv', desc='Create virtual environment')
    run('source .venv/bin/activate && pip install -U pip', desc='Upgrade pip')
    run('source .venv/bin/activate && pip install -r requirements.txt', desc='Install dependencies')
    # 2. Run all checks
    run('source .venv/bin/activate && python scripts/run_all_checks.py --parallel', desc='Run all rule checks')
    # 3. Run tests with coverage
    run('source .venv/bin/activate && pytest --cov=. --cov-report=term-missing', desc='Run tests with coverage')
    # 4. Lint, type, and security checks
    run('source .venv/bin/activate && black --check .', desc='Black formatting')
    run('source .venv/bin/activate && flake8 .', desc='Flake8 linting')
    run('source .venv/bin/activate && mypy .', desc='Mypy type checking')
    run('source .venv/bin/activate && bandit -r .', desc='Bandit security scan')
    logger.info("\n[dev_env] All checks passed! Ready for development.")
    logger.info("If you encounter issues, see the README troubleshooting section.")

if __name__ == "__main__":
    main()
