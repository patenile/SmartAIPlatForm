"""
Test suite for Environment Variability for run_all_checks.py
# category: Environment Variability
"""
import sys
import subprocess
import pytest
from pathlib import Path
import os

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_missing_env_var(monkeypatch):
    monkeypatch.delenv("PATH", raising=False)
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True)
    assert result.returncode != 0 or "error" in result.stdout.lower() or "error" in result.stderr.lower()

def test_different_python_versions():
    # Placeholder: would require multiple Python versions
    assert True

def test_virtual_env():
    # Placeholder: would require running in a venv
    assert True
