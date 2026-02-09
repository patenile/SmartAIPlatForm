
#!/usr/bin/env python3
"""
Advanced custom test runner for SmartAIPlatform with rich progress bar, live table, parallel execution, and enhanced reporting.
Features:
- Discovers and runs all test_*.py files in the tests/ directory using pytest.
- Shows a rich progress bar with ETA, speed, and per-test status.
- Runs tests in parallel for speed.
- Summarizes results with a live table and color-coded output.
- Generates JUnit XML and HTML reports for CI integration.
- Ensures tests/conftest.py is always loaded for common test configuration.
"""
import os
import sys
import subprocess
import multiprocessing
import time
from pathlib import Path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from scripts.notify_slack import send_slack_notification
from scripts.notify_email import send_email_notification
from rich.progress import Progress, BarColumn, TimeElapsedColumn, TimeRemainingColumn, SpinnerColumn, TextColumn, MofNCompleteColumn, TaskProgressColumn, ProgressColumn
from rich.table import Table
from rich.console import Console
from rich import box
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from collections import defaultdict
from scripts.central_logger import get_logger
from scripts.central_args import ArgParserManager
from scripts.report_helpers import generate_html_report, generate_md_report, generate_pr_summary
from scripts.report_dashboard import generate_dashboard

def discover_test_files(test_dir="tests", tag=None):
    test_files = []
    for file in Path(test_dir).glob("test_*.py"):
        if file.is_file():
            if tag:
                with open(file, "r", encoding="utf-8") as f:
                    content = f.read()
                if f"@pytest.mark.{tag}" not in content:
                    continue
            test_files.append(str(file))
    return sorted(test_files)

def run_test_file(test_file, junit_dir=None, html_dir=None, live_log_callback=None, retries=1, retry_delay=2):
    cmd = [sys.executable, "-m", "pytest", test_file, "-q"]
    if junit_dir:
        junit_path = os.path.join(junit_dir, f"junit_{Path(test_file).stem}.xml")
        cmd += ["--junitxml", junit_path]
    if html_dir:
        html_path = os.path.join(html_dir, f"report_{Path(test_file).stem}.html")
        cmd += ["--html", html_path, "--self-contained-html"]
    env = os.environ.copy()
    env["PYTHONPATH"] = os.getcwd()
    attempt = 0
    while attempt < retries:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, cwd=os.getcwd())
        stdout_lines = []
        stderr_lines = []
        def stream_output(pipe, lines, callback):
            for line in iter(pipe.readline, ''):
                lines.append(line)
                if callback:
                    callback(line)
            pipe.close()
        threads = []
        if live_log_callback:
            threads.append(threading.Thread(target=stream_output, args=(proc.stdout, stdout_lines, live_log_callback)))
            threads.append(threading.Thread(target=stream_output, args=(proc.stderr, stderr_lines, live_log_callback)))
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        else:
            stdout, stderr = proc.communicate()
            stdout_lines = stdout.splitlines(keepends=True)
            stderr_lines = stderr.splitlines(keepends=True)
        returncode = proc.wait()
        if returncode == 0 or attempt == retries - 1:
            break
        time.sleep(retry_delay)
        attempt += 1
    return (test_file, returncode, ''.join(stdout_lines), ''.join(stderr_lines))

def estimate_test_runtime(test_file):
    # Placeholder: Use previous run durations if available, else default
    # In a real system, load from a cache or database
    return 1.0  # seconds (default)

def shard_tests_by_runtime(test_files, num_shards):
    # Greedy bin-packing to balance estimated runtimes
    shards = [[] for _ in range(num_shards)]
    shard_times = [0.0] * num_shards
    for f in sorted(test_files, key=estimate_test_runtime, reverse=True):
        idx = shard_times.index(min(shard_times))
        shards[idx].append(f)
        shard_times[idx] += estimate_test_runtime(f)
    return shards

def run_tests_with_progress_parallel(test_files, max_workers=4, junit_dir=None, html_dir=None, fail_fast=False, group_by=None, tag=None, dynamic_workers=False, shard_by_runtime=False, retries=1, retry_delay=2):
    if dynamic_workers:
        max_workers = min(len(test_files), multiprocessing.cpu_count())
    if shard_by_runtime:
        shards = shard_tests_by_runtime(test_files, max_workers)
        test_files = [f for shard in shards for f in shard]
    results = []
    console = Console()
    status_map = {}
    table = Table("Test File", "Status", "Output", box=box.SIMPLE, show_lines=True)
    group_map = defaultdict(list)
    if group_by:
        for f in test_files:
            group = group_by(f)
            group_map[group].append(f)
    else:
        group_map["all"] = test_files
    stop_event = threading.Event()
    def live_log(line):
        if not stop_event.is_set():
            console.print(line.rstrip())
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        transient=True,
    ) as progress:
        group_tasks = {g: progress.add_task(f"{g} group", total=len(files)) for g, files in group_map.items()}
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_file = {}
            for group, files in group_map.items():
                for f in files:
                    future = executor.submit(run_test_file, f, junit_dir, html_dir, live_log, retries, retry_delay)
                    future_to_file[future] = (f, group)
            for future in as_completed(future_to_file):
                test_file, group = future_to_file[future]
                test_file, returncode, stdout, stderr = future.result()
                status = "PASS" if returncode == 0 else "FAIL"
                color = "green" if status == "PASS" else "red"
                status_map[test_file] = status
                table.add_row(test_file, f"[{color}]{status}[/{color}]", (stdout + stderr)[-200:])
                progress.update(group_tasks[group], advance=1, description=f"{test_file} [{color}]{status}[/{color}]")
                results.append((test_file, returncode, stdout, stderr))
                if fail_fast and returncode != 0:
                    stop_event.set()
                    break
    console.print(table)
    return results

def print_summary(results, logger):
    failed = [f for f, r, _, _ in results if r != 0]
    passed = [f for f, r, _, _ in results if r == 0]
    logger.info("\nTest Summary:")
    logger.info(f"  Passed: {len(passed)}")
    logger.info(f"  Failed: {len(failed)}")
    if failed:
        logger.error(f"\nFailed test files:")
        for f in failed:
            logger.error(f"  - {f}")
    else:
        logger.info("\nAll tests passed.")

def build_coverage_reports(results, logger):
    # Placeholder: In a real system, parse test results for coverage/category info
    # Here, we simulate a single module with all categories missing if any test failed
    module_name = "Unknown"
    all_categories = [
        "CLI Argument Coverage", "Output and Reporting", "Integration with Rule Scripts", "Error Handling", "Parallel Execution", "Edge Cases", "Automation and CI Integration", "Documentation and Help", "Resource Limits", "Permission and Access", "Environment Variability", "Logging and Audit", "Internationalization", "Regression and Upgrade", "User Experience", "Security", "Custom Configurations", "Advanced and Specialized Coverage", "Automation and Setup Tests", "Resilience and Future-Proofing Tests", "Rare and Complex Scenario Tests", "Security", "Safety", "Maintainability, and Scalability Tests"
    ]
    failed = [f for f, r, _, _ in results if r != 0]
    missing = all_categories if failed else []
    # Generate PR summary
    generate_pr_summary([(module_name, missing)])
    # Generate Markdown and HTML reports (simulate)
    md_report = ["# Module Test Coverage Report", "", "## Test Results", ""]
    md_report += [f"- {f}: {'PASS' if r == 0 else 'FAIL'}" for f, r, _, _ in results]
    generate_md_report(md_report)
    html_report = ["<html><head><title>Module Test Coverage Report</title></head><body>", "<h1>Module Test Coverage Report</h1>", "<ul>"]
    html_report += [f"<li>{f}: {'PASS' if r == 0 else 'FAIL'}</li>" for f, r, _, _ in results]
    html_report += ["</ul></body></html>"]
    generate_html_report(html_report)
    # Generate dashboard (simulate)
    def fake_parse_template(template):
        return (missing, [], [])
    generate_dashboard(["module_testing_template.py"], all_categories, fake_parse_template)
    logger.info("Coverage reports and dashboard updated.")

def main():
    parser_manager = ArgParserManager()
    parser = parser_manager.parser
    parser.add_argument("--max-workers", type=int, default=4, help="Number of parallel workers (default: 4)")
    parser.add_argument("--junit-dir", type=str, default=None, help="Directory to write JUnit XML reports")
    parser.add_argument("--html-dir", type=str, default=None, help="Directory to write HTML reports")
    parser.add_argument("--fail-fast", action="store_true", help="Stop on first failure")
    parser.add_argument("--tag", type=str, default=None, help="Only run tests with this pytest marker/tag")
    parser.add_argument("--group-by", type=str, default=None, help="Group progress by: module, category, or none")
    parser.add_argument("--dynamic-workers", action="store_true", help="Scale workers to CPU count and test count")
    parser.add_argument("--shard-by-runtime", action="store_true", help="Distribute tests by estimated runtime for optimal parallelism")
    parser.add_argument("--notify-slack", action="store_true", help="Send Slack notification on failure")
    parser.add_argument("--notify-email", action="store_true", help="Send email notification on failure")
    parser.add_argument("--retries", type=int, default=1, help="Number of retries for failed tests")
    parser.add_argument("--retry-delay", type=int, default=2, help="Delay (seconds) between retries")
    args = parser.parse_args()
    logger = get_logger(debug=getattr(args, 'debug', False))
    try:
        group_by = None
        if args.group_by == "module":
            group_by = lambda f: Path(f).stem.split('_')[1] if '_' in Path(f).stem else 'misc'
        elif args.group_by == "category":
            group_by = lambda f: "category"  # Placeholder
        test_files = discover_test_files(tag=args.tag)
        if not test_files:
            logger.error("No test files found.")
            sys.exit(1)
        logger.info(f"Discovered {len(test_files)} test files.")
        junit_dir = args.junit_dir
        html_dir = args.html_dir
        if junit_dir:
            os.makedirs(junit_dir, exist_ok=True)
        if html_dir:
            os.makedirs(html_dir, exist_ok=True)
        results = run_tests_with_progress_parallel(
            test_files,
            max_workers=args.max_workers,
            junit_dir=junit_dir,
            html_dir=html_dir,
            fail_fast=args.fail_fast,
            group_by=group_by,
            tag=args.tag,
            dynamic_workers=args.dynamic_workers,
            shard_by_runtime=args.shard_by_runtime,
            retries=args.retries,
            retry_delay=args.retry_delay
        )
        print_summary(results, logger)
        build_coverage_reports(results, logger)
        failed = [f for f, r, _, _ in results if r != 0]
        if failed:
            fail_msg = f"Test failures detected in files: {', '.join(failed)}"
            if args.notify_slack:
                send_slack_notification(fail_msg)
            if args.notify_email:
                send_email_notification(subject="Test Failures in SmartAIPlatform", body=fail_msg)
        sys.exit(1 if failed else 0)
    except Exception as e:
        logger.error(f"Exception: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
