"""
Test suite for Resource Limits for run_all_checks.py
# category: Resource Limits
"""
import sys
import subprocess
import pytest
from pathlib import Path
import resource

RUN_ALL_CHECKS = str(Path(__file__).parent.parent / "scripts" / "run_all_checks.py")

def test_memory_limit():
    # Set a low memory limit and run
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    try:
        resource.setrlimit(resource.RLIMIT_AS, (128 * 1024 * 1024, hard))  # 128MB
        result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True)
        assert result.returncode in (0, 1)
    finally:
        resource.setrlimit(resource.RLIMIT_AS, (soft, hard))

def test_cpu_limit():
    # Set a low CPU time limit and run
    soft, hard = resource.getrlimit(resource.RLIMIT_CPU)
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (1, hard))  # 1 second
        result = subprocess.run([sys.executable, RUN_ALL_CHECKS], capture_output=True, text=True)
        assert result.returncode in (0, 1)
    finally:
        resource.setrlimit(resource.RLIMIT_CPU, (soft, hard))
