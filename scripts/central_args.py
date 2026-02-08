#!/usr/bin/env python3
"""
Category: utilities, cli
"""
"""
Centralized argument parser for all SmartAIPlatform scripts.
"""
import argparse

def get_arg_parser():
    parser = argparse.ArgumentParser(description="SmartAIPlatform unified CLI", allow_abbrev=True)
    parser.add_argument('--debug', action='store_true', help='Enable debug logging for all components')
    parser.add_argument('--list-categories', action='store_true', help='List only available categories')
    parser.add_argument('--report', choices=['table', 'markdown', 'html', 'plain'], default='markdown', help='Report format to generate (default: markdown)')
    parser.add_argument('--autofix', action='store_true', help='Auto-fix issues or entries')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without making them')
    parser.add_argument('--all', action='store_true', help='Run all check scripts')
    parser.add_argument('--category', type=str, help='Run checks in a category')
    parser.add_argument('--script', type=str, help='Run a specific script by name')
    parser.add_argument('--list', action='store_true', help='List available categories/scripts')
    parser.add_argument('--parallel', action='store_true', help='Run checks in parallel')
    # Add more global arguments here as needed
    return parser
