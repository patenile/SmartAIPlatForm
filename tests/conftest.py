# conftest.py for SmartAIPlatform tests
import os

def pytest_configure(config):
    os.environ["TEST_MODE"] = "1"
