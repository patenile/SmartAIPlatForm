#!/usr/bin/env python3
"""
Category: reporting, utilities
"""
"""
Markdown/HTML/PR summary helpers split from reporting.py
"""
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

def generate_html_report(html_report):
    with open('docs/testing/module_coverage_report.html', 'w', encoding='utf-8') as f:
        f.write('\n'.join(html_report))
    return True

def generate_md_report(md_report):
    with open('docs/testing/module_coverage_report.md', 'w', encoding='utf-8') as f:
        f.write('\n'.join(md_report))
    return True
