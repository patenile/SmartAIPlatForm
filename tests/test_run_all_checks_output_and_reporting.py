"""
Test suite for Output and Reporting category for run_all_checks.py
# category: Output and Reporting
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_output_format_table():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--report", "table"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "PASS" in result.stdout or "FAIL" in result.stdout

def test_output_format_markdown():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--report", "markdown"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "#" in result.stdout or "PASS" in result.stdout

def test_output_format_html():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--report", "html"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "<html" in result.stdout or "PASS" in result.stdout

def test_output_format_plain():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--report", "plain"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "PASS" in result.stdout or "FAIL" in result.stdout

def test_output_statuses():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True)
    assert any(status in result.stdout for status in ["PASS", "FAIL", "TIMEOUT"])

def test_output_logs():
    log_path = Path("logs")
    assert log_path.exists()
    assert any(f.suffix == ".log" for f in log_path.iterdir())
