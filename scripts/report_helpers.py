#!/usr/bin/env python3
"""
Category: reporting, utilities
"""
"""
Markdown/HTML/PR summary helpers split from reporting.py
"""
from scripts.central_logger import get_logger

def generate_pr_summary(missing_summary):
    pr_summary = []
    for module, missing in missing_summary:
        if missing:
            pr_summary.append(f"Module '{module}' is missing test categories: {', '.join(missing)}")
    if pr_summary:
        summary_text = '\n'.join(pr_summary)
        with open('docs/testing/module_coverage_pr_summary.txt', 'w', encoding='utf-8') as f:
            f.write(summary_text)
    return pr_summary
def generate_pr_summary(*args, logger=None, **kwargs):
    if logger is None:
        logger = get_logger()
    # ...existing code...

def generate_html_report(html_report):
    with open('docs/testing/module_coverage_report.html', 'w', encoding='utf-8') as f:
        f.write('\n'.join(html_report))
    return True
def generate_html_report(*args, logger=None, **kwargs):
    if logger is None:
        logger = get_logger()
    # ...existing code...

def generate_md_report(md_report):
    with open('docs/testing/module_coverage_report.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(md_report))
    return True
def generate_md_report(*args, logger=None, **kwargs):
    if logger is None:
        logger = get_logger()
    # ...existing code...
