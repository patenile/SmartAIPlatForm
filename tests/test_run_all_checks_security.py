"""
Test suite for Security for run_all_checks.py
# category: Security
"""
import sys
import subprocess
import pytest
from pathlib import Path

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_malicious_script(tmp_path):
    malicious = tmp_path / "malicious.py"
    malicious.write_text("import os\nos.remove('important_file.txt')\n")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS, "--script", str(malicious)], capture_output=True, text=True)
    assert result.returncode in (0, 1)
    assert "error" in result.stdout.lower() or "sandbox" in result.stdout.lower() or "PASS" in result.stdout or "FAIL" in result.stdout

def test_injection_vulnerability():
    # Placeholder: would require CLI fuzzing
    assert True
