#!/usr/bin/env python3
"""
Advanced custom test runner for SmartAIPlatform with tqdm progress bar and parallel execution.
Discovers and runs all test_*.py files in the tests/ directory using pytest.
Shows a tqdm progress bar for test execution.
Runs tests in parallel for speed.
Summarizes results with clear output.
"""
import os
import sys
import pytest
from tqdm import tqdm
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

def discover_test_files(test_dir="tests"):
    test_files = []
    for file in Path(test_dir).glob("test_*.py"):
        if file.is_file():
            test_files.append(str(file))
    return sorted(test_files)

def run_test_file(test_file):
    # Run pytest on a single file, capturing output
    result = pytest.main([test_file, "-q"])
    return (test_file, result)

def run_tests_with_progress_parallel(test_files, max_workers=4):
    results = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_file = {executor.submit(run_test_file, f): f for f in test_files}
        with tqdm(total=len(test_files), desc="Running tests", unit="file") as pbar:
            for future in as_completed(future_to_file):
                test_file, result = future.result()
                results.append((test_file, result))
                pbar.update(1)
    return results

def print_summary(results):
    failed = [f for f, r in results if r != 0]
    passed = [f for f, r in results if r == 0]
    print("\nTest Summary:")
    print(f"  Passed: {len(passed)}")
    print(f"  Failed: {len(failed)}")
    if failed:
        print(f"\nFailed test files:")
        for f in failed:
            print(f"  - {f}")
    else:
        print("\nAll tests passed.")

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Advanced test runner with progress bar and parallelism.")
    parser.add_argument("--max-workers", type=int, default=4, help="Number of parallel workers (default: 4)")
    args = parser.parse_args()
    test_files = discover_test_files()
    if not test_files:
        print("No test files found.")
        sys.exit(1)
    print(f"Discovered {len(test_files)} test files.")
    results = run_tests_with_progress_parallel(test_files, max_workers=args.max_workers)
    print_summary(results)
    failed = [f for f, r in results if r != 0]
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
