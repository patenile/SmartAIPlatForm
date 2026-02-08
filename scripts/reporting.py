#!/usr/bin/env python3
def generate_dashboard(templates, relevant_categories, parse_template):
    dashboard_path = 'docs/testing/module_coverage_dashboard.md'
    total_modules = len(templates)
    dashboard = ["# Module Test Coverage Dashboard\n"]
    dashboard.append(f"**Generated:** {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    dashboard.append("| Module | Total Categories | Covered | Missing | Coverage % | Progress |\n|--------|-----------------|---------|--------|------------|----------|")
    for template in templates:
        module_name = __import__('pathlib').Path(template).stem.replace('module_testing_template', '').strip('_') or 'Unknown'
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
    return dashboard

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