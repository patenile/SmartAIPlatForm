"""
Test suite for Internationalization for run_all_checks.py
# category: Internationalization
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_non_ascii_filenames(tmp_path):
    non_ascii = tmp_path / "тест.py"
    non_ascii.write_text("print('ok')")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(non_ascii)], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "PASS" in result.stdout or "FAIL" in result.stdout or "error" in result.stdout.lower()

def test_non_ascii_content(tmp_path):
    non_ascii = tmp_path / "test_nonascii.py"
    non_ascii.write_text("print('你好')")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(non_ascii)], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "PASS" in result.stdout or "FAIL" in result.stdout or "error" in result.stdout.lower()
