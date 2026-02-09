"""
Test suite for User Experience for run_all_checks.py
# category: User Experience
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_interactive_prompts():
    # Placeholder: would require interactive input simulation
    assert True

def test_error_messages_and_suggestions():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script"], capture_output=True, text=True)
    assert result.returncode != 0
    assert "error" in result.stderr.lower() or "suggestion" in result.stderr.lower() or "required" in result.stderr.lower()
