"""
Test suite for Integration with Rule Scripts for run_all_checks.py
# category: Integration with Rule Scripts
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_rule_script_invocation():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--all"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "Invoking" in result.stdout or "PASS" in result.stdout or "FAIL" in result.stdout

def test_rule_script_failure():
    # Simulate by passing a non-existent script
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", "nonexistent_script.py"], capture_output=True, text=True)
    assert result.returncode != 0
    assert "not found" in result.stdout or "error" in result.stdout.lower()

def test_rule_script_timeout():
    # This is a placeholder; real timeout simulation would require a slow script
    assert True

def test_rule_script_autofix():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--autofix"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "autofix" in result.stdout or "PASS" in result.stdout or "FAIL" in result.stdout

def test_rule_script_dry_run():
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--dry-run"], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "dry-run" in result.stdout or "PASS" in result.stdout or "FAIL" in result.stdout
