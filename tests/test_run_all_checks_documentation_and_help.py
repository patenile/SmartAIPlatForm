"""
Test suite for Documentation and Help for run_all_checks.py
# category: Documentation and Help
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_help_output():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--help"], capture_output=True, text=True)
    assert result.returncode == 0
    assert "usage" in result.stdout.lower() or "help" in result.stdout.lower()

def test_usage_instructions():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--help"], capture_output=True, text=True)
    assert "usage" in result.stdout.lower()

def test_error_messages():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script"], capture_output=True, text=True)
    assert result.returncode != 0
    assert "error" in result.stderr.lower() or "required" in result.stderr.lower()
