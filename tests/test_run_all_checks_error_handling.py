"""
Test suite for Error Handling category for run_all_checks.py
# category: Error Handling
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_missing_required_arguments():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script"], capture_output=True, text=True)
    assert result.returncode != 0
    assert "error" in result.stderr.lower() or "required" in result.stderr.lower()

def test_invalid_category():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--category", "invalidcat"], capture_output=True, text=True)
    assert result.returncode != 0
    assert "invalid" in result.stdout.lower() or "not found" in result.stdout.lower()

def test_broken_missing_rule_script():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", "missing_script.py"], capture_output=True, text=True)
    assert result.returncode != 0
    assert "not found" in result.stdout.lower() or "error" in result.stdout.lower()

def test_env_var_error(monkeypatch):
    monkeypatch.delenv("PATH", raising=False)
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True)
    assert result.returncode != 0 or "error" in result.stdout.lower() or "error" in result.stderr.lower()

def test_permission_error(tmp_path):
    # Simulate by making a file read-only
    dummy = tmp_path / "readonly.py"
    dummy.write_text("print('test')")
    dummy.chmod(0o400)
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(dummy)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "permission" in result.stdout.lower() or "denied" in result.stdout.lower() or "error" in result.stdout.lower()
