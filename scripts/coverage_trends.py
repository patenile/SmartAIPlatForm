#!/usr/bin/env python3
"""
Category: analytics, reporting
"""
import json
import datetime

def get_coverage_trends(history_path, logger=None):
    if not history_path or not history_path.endswith('.json'):
        return []
    if logger is None:
        from scripts.central_logger import get_logger
        logger = get_logger()
    try:
        with open(history_path, 'r', encoding='utf-8') as f:
            history = json.load(f)
        if not history or len(history) < 2:
            return ["Not enough data for trend analysis."]
        trends = []
        for i in range(1, len(history)):
            prev = history[i-1]
            curr = history[i]
            prev_missing = sum(len(m['missing']) for m in prev['modules'])
            curr_missing = sum(len(m['missing']) for m in curr['modules'])
            timestamp = curr.get('timestamp', 'unknown')
            delta = curr_missing - prev_missing
            trend = f"{timestamp}: Missing categories changed by {delta} (current: {curr_missing}, previous: {prev_missing})"
            trends.append(trend)
        if logger:
            logger.info("Historical coverage trend analysis completed.")
        return trends
    except Exception as e:
        if logger:
            logger.error(f"Failed to analyze coverage trends: {e}")
        return ["Trend analysis failed."]