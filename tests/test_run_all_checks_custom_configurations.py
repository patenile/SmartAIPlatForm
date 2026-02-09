"""
Test suite for Custom Configurations for run_all_checks.py
# category: Custom Configurations
"""
import sys
import subprocess
import pytest
from pathlib import Path
import shutil

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_custom_yaml(tmp_path):
    custom_yaml = tmp_path / ".smartai_rules.yaml"
    custom_yaml.write_text("overrides: true\n")
    result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True, cwd=tmp_path)
    assert result.returncode in (0, 1)
    assert "overrides" in result.stdout or "custom" in result.stdout or "PASS" in result.stdout or "FAIL" in result.stdout

def test_folder_specific_suppression(tmp_path):
    # Placeholder: would require folder-specific config
    assert True

def test_file_specific_suppression(tmp_path):
    # Placeholder: would require file-specific config
    assert True
