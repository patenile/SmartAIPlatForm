#!/usr/bin/env python3
"""
Automation script to check test category coverage for each module using module_testing_template.md files.
Generates a summary report of missing and excluded categories for review.
"""

import os
import re
import glob
import sys
import json
import argparse
import yaml
from pathlib import Path
import pathlib
# Ensure project root is importable regardless of cwd
project_root = pathlib.Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(project_root))
from scripts.central_logger import get_logger
from scripts.central_args import get_arg_parser
from scripts.notify_email import send_email_notification
from scripts.notify_slack import send_slack_notification
from scripts.test_mapping import get_test_category_map, language_patterns
from scripts.self_healing import create_missing_test_issue
from scripts.coverage_alerts import get_subscribed_maintainers, notify_subscribers
from scripts.external_quality import run_external_quality_checks
from scripts.coverage_trends import get_coverage_trends
from scripts.template_parser_utils import parse_template, TEMPLATE_PATTERN
from scripts.report_dashboard import generate_dashboard
from scripts.report_helpers import generate_pr_summary, generate_html_report, generate_md_report
from scripts.template_categories import CATEGORIES


def main():
    parser = get_arg_parser()
    test_mode = os.environ.get("TEST_MODE") == "1"
    parser.add_argument('--autogen-stubs', action='store_true', help='Auto-generate test stubs for missing categories')
    central_args, unknown = parser.parse_known_args([] if test_mode else None)
    args = central_args
    logger = get_logger(debug=args.debug)

    # Historical analytics/trend tracking
    trend_summary = get_coverage_trends('docs/testing/.coverage_history.json', logger)

    # Integrate with external quality/compliance tools
    external_results = run_external_quality_checks(logger)
    md_report = ["# Module Test Coverage Report\n"]
    html_report = ["<html><head><title>Module Test Coverage Report</title></head><body>", "<h1>Module Test Coverage Report</h1>"]
    if external_results:
        md_report.append("\n## External Quality/Compliance Results\n")
        html_report.append("<h2>External Quality/Compliance Results</h2>")
        for tool, result in external_results.items():
            md_report.append(f"- {tool}: {result}")
            html_report.append(f"<b>{tool}:</b> {result}<br>")
    if trend_summary:
        md_report.append("\n## Historical Coverage Trends\n")
        html_report.append("<h2>Historical Coverage Trends</h2>")
        md_report.extend(trend_summary)
        html_report.extend([f"<div>{line}</div>" for line in trend_summary])

    templates = glob.glob('docs/testing/module_testing_template*.md')
    if not templates:
        logger.error("No module_testing_template.md files found in docs/testing/.")
        if not test_mode:
            sys.exit(1)
        else:
            logger.info("[TEST_MODE] Would exit due to missing templates, skipping sys.exit.")
            return

    missing_summary = []

    for template in templates:
        module_name = Path(template).stem.replace('module_testing_template', '').strip('_') or 'Unknown'
        md_report.append(f"## Module: {module_name}\n")
        html_report.append(f"<h2>Module: {module_name}</h2>")
        # Support per-module config for category relevance
        config_path = f"docs/testing/module_{module_name}_test_config.yaml"
        relevant_categories = CATEGORIES
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
                if config and 'categories' in config:
                    relevant_categories = config['categories']
                    logger.info(f"Using per-module config for {module_name}: {relevant_categories}")
                else:
                    logger.warning(f"Config file {config_path} found but no 'categories' key present.")
            except Exception as e:
                logger.error(f"Failed to load per-module config for {module_name}: {e}")
        missing, excluded, malformed = parse_template(template)
        # Filter missing/excluded by relevant categories
        missing = [cat for cat in missing if cat in relevant_categories]
        excluded = [item for item in excluded if item[0] in relevant_categories]
        # Auto-update template with new categories
        with open(template, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        existing_categories = set()
        for line in lines:
            m = TEMPLATE_PATTERN.match(line)
            if m:
                cat = m.group(1).strip()
                existing_categories.add(cat)
        new_cats = [cat for cat in relevant_categories if cat not in existing_categories]
        if new_cats:
            logger.info(f"Auto-updating {template} with new categories: {new_cats}")
            # Insert new categories before the end of the checklist table
            table_end = None
            for idx, line in enumerate(lines):
                if line.strip().startswith('| Security, Safety, Maintainability, and Scalability Tests'):
                    table_end = idx + 1
                    break
            if table_end:
                for cat in new_cats:
                    lines.insert(table_end, f"| {cat} | [ ] |  |\n")
                    table_end += 1
                with open(template, 'w', encoding='utf-8') as f:
                    f.writelines(lines)

        # Multi-language detection and test mapping (modularized)
        test_category_map = get_test_category_map('tests/', relevant_categories, logger)

        # Advanced auto-generation of test stubs for missing categories (Python only for now)
        if args.autogen_stubs and missing:
            test_stub_dir = Path('tests')
            test_stub_dir.mkdir(exist_ok=True)
            stub_file = test_stub_dir / f"test_{module_name}.py"
            stub_lines = []
            stub_lines.append(f"# Auto-generated test stubs for module: {module_name}\n")
            stub_lines.append("import pytest\n")
            for cat in missing:
                func_name = f"test_{cat.lower().replace(' ', '_').replace(',', '').replace('/', '_')}"
                stub_lines.append(f"@pytest.mark.category('{cat}')\n")
                stub_lines.append(f"def {func_name}():\n    '''\n    Auto-generated test stub for category: {cat}\n    '''\n    # TODO: Implement test logic for {cat}\n    assert False, 'Test not implemented.'\n\n")
            # Append or create stub file
            if stub_file.exists():
                with open(stub_file, 'a', encoding='utf-8') as f:
                    f.writelines(stub_lines)
                logger.info(f"Appended test stubs to {stub_file}")
            else:
                with open(stub_file, 'w', encoding='utf-8') as f:
                    f.writelines(stub_lines)
                logger.info(f"Created new test stub file: {stub_file}")

        # Add mapping info to report (multi-language)
        md_report.append("\n## Test Category Mapping (Multi-language)\n")
        html_report.append("<h2>Test Category Mapping (Multi-language)</h2>")
        for cat in relevant_categories:
            for lang in language_patterns:
                if test_category_map[cat][lang]:
                    md_report.append(f"- {cat} ({lang}): {', '.join(test_category_map[cat][lang])}")
                    html_report.append(f"<b>{cat} ({lang}):</b> {', '.join(test_category_map[cat][lang])}<br>")
                else:
                    md_report.append(f"- {cat} ({lang}): No tagged tests found")
                    html_report.append(f"<b>{cat} ({lang}):</b> No tagged tests found<br>")
        if missing:
            md_report.append("**Missing categories:**\n")
            md_report.extend([f"- {cat}" for cat in missing])
            html_report.append("<b>Missing categories:</b><ul>")
            html_report.extend([f"<li>{cat}</li>" for cat in missing])
            html_report.append("</ul>")
            # Suggest test skeletons for each missing category
            md_report.append("**Suggested test skeletons:**\n")
            html_report.append("<b>Suggested test skeletons:</b><ul>")
            for cat in missing:
                skeleton = f"@pytest.mark.category('{cat}')\ndef test_{cat.lower().replace(' ', '_').replace(',', '').replace('/', '_')}():\n    '''\n    Auto-generated test stub for category: {cat}\n    '''\n    # TODO: Implement test logic for {cat}\n    assert False, 'Test not implemented.'"
                md_report.append(f"```python\n{skeleton}\n```")
                html_report.append(f"<li><pre>{skeleton}</pre></li>")
            html_report.append("</ul>")
            missing_summary.append((module_name, missing))
            # Self-healing automation: auto-create issue/task for missing tests
            create_missing_test_issue(module_name, missing, logger)
        else:
            md_report.append("All categories implemented.\n")
            html_report.append("<b>All categories implemented.</b><br>")
        if excluded:
            md_report.append("**Excluded categories:**\n")
            html_report.append("<b>Excluded categories:</b><ul>")
            unclear_exclusions = []
            for cat, reason in excluded:
                md_report.append(f"- {cat} (Reason: {reason})")
                html_report.append(f"<li>{cat} (Reason: {reason})</li>")
                if not reason or reason.strip() in ["", "none", "n/a", "not relevant", "irrelevant", "unknown"]:
                    unclear_exclusions.append((cat, reason))
            html_report.append("</ul>")
            if unclear_exclusions:
                md_report.append("**Unclear exclusion reasons:**\n")
                md_report.extend([f"- {cat} (Reason: {reason})" for cat, reason in unclear_exclusions])
                html_report.append("<b>Unclear exclusion reasons:</b><ul>")
                html_report.extend([f"<li>{cat} (Reason: {reason})</li>" for cat, reason in unclear_exclusions])
                html_report.append("</ul>")
        if malformed:
            md_report.append("**Malformed checklist entries:**\n")
            md_report.extend([f"- Line {idx}: {entry} [{reason}]" for idx, entry, reason in malformed])
            html_report.append("<b>Malformed checklist entries:</b><ul>")
            html_report.extend([f"<li>Line {idx}: {entry} [{reason}]</li>" for idx, entry, reason in malformed])
            html_report.append("</ul>")
        md_report.append("")
    html_report.append("</body></html>")

    if hasattr(args, 'report') and args.report == 'markdown':
        with open('docs/testing/module_coverage_report.md', 'w', encoding='utf-8') as f:
            f.write('\n'.join(md_report))
        logger.info("Markdown report written to docs/testing/module_coverage_report.md")
    elif hasattr(args, 'report') and args.report == 'html':
        with open('docs/testing/module_coverage_report.html', 'w', encoding='utf-8') as f:
            f.write('\n'.join(html_report))
        logger.info("HTML report written to docs/testing/module_coverage_report.html")

    # Generate advanced coverage dashboard (Markdown)
    dashboard_path = 'docs/testing/module_coverage_dashboard.md'
    total_modules = len(templates)
    dashboard = ["# Module Test Coverage Dashboard\n"]
    dashboard.append(f"**Generated:** {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    dashboard.append("| Module | Total Categories | Covered | Missing | Coverage % | Progress |\n|--------|-----------------|---------|--------|------------|----------|")
    for template in templates:
        module_name = Path(template).stem.replace('module_testing_template', '').strip('_') or 'Unknown'
        missing, excluded, malformed = parse_template(template)
        covered = len([cat for cat in relevant_categories if cat not in missing])
        total = len(relevant_categories)
        coverage_pct = 100 * covered / total if total else 0
        progress_bar = f"{'█' * int(coverage_pct // 5)}{'░' * (20 - int(coverage_pct // 5))}"
        dashboard.append(f"| {module_name} | {total} | {covered} | {len(missing)} | {coverage_pct:.1f}% | {progress_bar} |")
    avg_coverage = sum([100 * (len([cat for cat in relevant_categories if cat not in parse_template(t)[0]]) / len(relevant_categories)) for t in templates]) / total_modules if total_modules else 0
    dashboard.append(f"\n**Average Coverage:** {avg_coverage:.1f}%\n")
    dashboard.append("\n---\n")
    dashboard.append("**Legend:**\n- █ = covered\n- ░ = missing\n- Coverage % = (Covered/Total Categories)\n")
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(dashboard))
    logger.info(f"Coverage dashboard written to {dashboard_path}")

    # Integrate with code review tools: output actionable summary for PR comments
    pr_summary = []
    for module, missing in missing_summary:
        if missing:
            pr_summary.append(f"Module '{module}' is missing test categories: {', '.join(missing)}")
    if pr_summary:
        summary_text = '\n'.join(pr_summary)
        with open('docs/testing/module_coverage_pr_summary.txt', 'w', encoding='utf-8') as f:
            f.write(summary_text)
        logger.info("PR summary for code review tools written to docs/testing/module_coverage_pr_summary.txt")

    # Track historical coverage
    history_path = 'docs/testing/.coverage_history.json'
    coverage_snapshot = {
        'timestamp': __import__('datetime').datetime.utcnow().isoformat(),
        'modules': []
    }
    for template in templates:
        module_name = Path(template).stem.replace('module_testing_template', '').strip('_') or 'Unknown'
        missing, excluded, malformed = parse_template(template)
        coverage_snapshot['modules'].append({
            'module': module_name,
            'missing': missing,
            'excluded': excluded,
            'malformed': malformed
        })
    try:
        if os.path.exists(history_path):
            with open(history_path, 'r', encoding='utf-8') as f:
                history = json.load(f)
        else:
            history = []
        history.append(coverage_snapshot)
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=2)
        logger.info(f"Historical coverage updated: {history_path}")
    except Exception as e:
        logger.error(f"Failed to update coverage history: {e}")

    # Alert maintainers for coverage regression
    regression_alert = False
    if os.path.exists(history_path):
        try:
            with open(history_path, 'r', encoding='utf-8') as f:
                history = json.load(f)
            if len(history) > 1:
                prev = history[-2]
                curr = history[-1]
                prev_missing = sum(len(m['missing']) for m in prev['modules'])
                curr_missing = sum(len(m['missing']) for m in curr['modules'])
                if curr_missing > prev_missing:
                    regression_alert = True
            if regression_alert:
                subject = "Module Test Coverage Regression Alert"
                body = f"Coverage regression detected: {curr_missing} missing categories (previous: {prev_missing}). Please investigate."
                send_email_notification(subject, body)
                send_slack_notification(body)
                logger.warning("Coverage regression alert sent to maintainers.")
        except Exception as e:
            logger.error(f"Failed to check coverage regression: {e}")

    # Notify maintainers if missing categories found
    if missing_summary:
        subject = "Module Test Coverage Alert: Missing Categories"
        body = "The following modules are missing test categories:\n\n"
        for module, cats in missing_summary:
            body += f"Module: {module}\n" + "\n".join([f"- {cat}" for cat in cats]) + "\n\n"
        send_email_notification(subject, body)
        send_slack_notification(body)
        logger.info("Notification sent to maintainers for missing categories.")
        # Notify subscribed maintainers
        subscribers = get_subscribed_maintainers()
        if subscribers:
            notify_subscribers(subscribers, subject, body, logger)
            logger.info(f"Coverage alert sent to subscribers: {', '.join(subscribers)}")

if __name__ == "__main__":
    main()
