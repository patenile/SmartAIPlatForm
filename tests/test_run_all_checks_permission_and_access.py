"""
Test suite for Permission and Access for run_all_checks.py
# category: Permission and Access
"""
import sys
import subprocess
import pytest
from pathlib import Path
import os

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_restricted_file_permissions(tmp_path):
    dummy = tmp_path / "readonly.py"
    dummy.write_text("print('test')")
    dummy.chmod(0o400)
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(dummy)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "permission" in result.stdout.lower() or "denied" in result.stdout.lower() or "error" in result.stdout.lower()

def test_logs_not_writable(monkeypatch):
    log_dir = Path("logs")
    if log_dir.exists():
        monkeypatch.setattr(os, "access", lambda path, mode: False)
        result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True)
        assert result.returncode != 0 or "error" in result.stdout.lower() or "permission" in result.stdout.lower()
