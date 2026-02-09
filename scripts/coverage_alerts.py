#!/usr/bin/env python3
import os
import json

SUBSCRIBERS_FILE = 'docs/testing/coverage_subscribers.json'

def get_subscribed_maintainers():
    if not os.path.exists(SUBSCRIBERS_FILE):
        return []
    try:
        with open(SUBSCRIBERS_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data.get('subscribers', [])
    except Exception:
        return []

def notify_subscribers(subscribers, subject, body, logger=None):
    for email in subscribers:
        # Simulate notification (extend for real email/slack integration)
        if logger is None:
            from scripts.central_logger import get_logger
            logger = get_logger()
        if logger:
            logger.info(f"Coverage alert sent to subscriber: {email} | Subject: {subject}")