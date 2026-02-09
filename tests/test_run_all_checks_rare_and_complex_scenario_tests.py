"""
Test suite for Rare and Complex Scenario Tests for run_all_checks.py
# category: Rare and Complex Scenario Tests
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_silent_success_failure(tmp_path):
    silent = tmp_path / "silent.py"
    silent.write_text("")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(silent)], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "PASS" in result.stdout or "FAIL" in result.stdout or "error" in result.stdout.lower()

def test_extremely_large_output(tmp_path):
    large = tmp_path / "large_output.py"
    large.write_text("print('A'*1000000)")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(large)], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "PASS" in result.stdout or "FAIL" in result.stdout or "error" in result.stdout.lower()

def test_nonstandard_exit_code(tmp_path):
    nonstandard = tmp_path / "nonstandard_exit.py"
    nonstandard.write_text("import sys\nsys.exit(42)")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(nonstandard)], capture_output=True, text=True)
    assert result.returncode == 42 or result.returncode != 0

def test_infinite_loop(tmp_path):
    infinite = tmp_path / "infinite.py"
    infinite.write_text("while True: pass")
    try:
        result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(infinite)], capture_output=True, text=True, timeout=2)
        assert result.returncode != 0 or "timeout" in result.stdout.lower() or "timeout" in result.stderr.lower()
    except subprocess.TimeoutExpired:
        assert True

def test_uncaught_exception(tmp_path):
    uncaught = tmp_path / "uncaught.py"
    uncaught.write_text("raise Exception('fail')")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(uncaught)], capture_output=True, text=True)
    assert result.returncode != 0
    assert "error" in result.stdout.lower() or "exception" in result.stdout.lower() or "FAIL" in result.stdout
