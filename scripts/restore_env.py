#!/usr/bin/env python3
"""
Restore .env from .env.local.backup if .env is missing or empty.
To be used as a pre-commit/pre-push hook or run manually.
"""
import os
import sys
from pathlib import Path

def restore_env():
    env_path = Path('.env')
    backup_path = Path('.env.local.backup')
    if not backup_path.exists():
        print("No .env.local.backup found. Nothing to restore.")
        return False
    if not env_path.exists() or env_path.stat().st_size == 0:
        print("Restoring .env from .env.local.backup...")
        env_path.write_bytes(backup_path.read_bytes())
        print(".env restored.")
        return True
    print(".env already exists and is not empty. No action taken.")
    return False

if __name__ == "__main__":
    restored = restore_env()
    sys.exit(0 if restored else 1)
