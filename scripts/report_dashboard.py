#!/usr/bin/env python3
"""
Category: reporting, utilities
"""
"""
Dashboard/report generation utilities split from reporting.py
"""
def generate_dashboard(templates, relevant_categories, parse_template, logger=None):
    if logger is None:
        from scripts.central_logger import get_logger
        logger = get_logger()
    dashboard_path = 'docs/testing/module_coverage_dashboard.md'
    total_modules = len(templates)
    dashboard = ["# Module Test Coverage Dashboard\n"]
    dashboard.append(f"**Generated:** {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    # Column widths
    col_widths = [18, 18, 9, 8, 12, 30]
    header = ["Module", "Total Categories", "Covered", "Missing", "Coverage %", "Progress"]
    sep = ["-" * w for w in col_widths]
    dashboard.append("| " + " | ".join([f"{h:<{w}}" for h, w in zip(header, col_widths)]) + " |")
    dashboard.append("|" + "|".join([f"{'-'*w}" for w in col_widths]) + "|")
    for template in templates:
        module_name = __import__('pathlib').Path(template).stem.replace('module_testing_template', '').strip('_') or 'Unknown'
        missing, excluded, malformed = parse_template(template)
        covered = len([cat for cat in relevant_categories if cat not in missing])
        total = len(relevant_categories)
        coverage_pct = 100 * covered / total if total else 0
        progress_bar = f"{'█' * int(coverage_pct // 5)}{'░' * (20 - int(coverage_pct // 5))}"
        row = [
            f"{module_name:<{col_widths[0]}}",
            f"{total:<{col_widths[1]}}",
            f"{covered:<{col_widths[2]}}",
            f"{len(missing):<{col_widths[3]}}",
            f"{coverage_pct:.1f}%".ljust(col_widths[4]),
            f"{progress_bar:<{col_widths[5]}}"
        ]
        dashboard.append("| " + " | ".join(row) + " |")
    avg_coverage = sum([100 * (len([cat for cat in relevant_categories if cat not in parse_template(t)[0]]) / len(relevant_categories)) for t in templates]) / total_modules if total_modules else 0
    dashboard.append(f"\n**Average Coverage:** {avg_coverage:.1f}%\n")
    dashboard.append("\n---\n")
    dashboard.append("**Legend:**\n- █ = covered\n- ░ = missing\n- Coverage % = (Covered/Total Categories)\n")
    with open(dashboard_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(dashboard))
    return dashboard
