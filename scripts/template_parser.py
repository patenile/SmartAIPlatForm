#!/usr/bin/env python3
"""
Category: utilities
"""
import re

TEMPLATE_PATTERN = re.compile(r'\|\s*([\w\s,\-/]+)\s*\|\s*([\[\]x~ ]*)\s*\|\s*(.*?)\|')
CATEGORIES = [
    "CLI Argument Coverage",
    "Output and Reporting",
    "Integration with Rule Scripts",
    "Error Handling",
    "Parallel Execution",
    "Edge Cases",
    "Automation and CI Integration",
    "Documentation and Help",
    "Resource Limits",
    "Permission and Access",
    "Environment Variability",
    "Logging and Audit",
    "Internationalization",
    "Regression and Upgrade",
    "User Experience",
    "Security",
    "Custom Configurations",
    "Advanced and Specialized Coverage",
    "Automation and Setup Tests",
    "Resilience and Future-Proofing Tests",
    "Rare and Complex Scenario Tests",
    "Security, Safety, Maintainability, and Scalability Tests"
]

def parse_template(path):
    missing = []
    excluded = []
    malformed = []
    with open(path, encoding='utf-8') as f:
        for idx, line in enumerate(f, 1):
            m = TEMPLATE_PATTERN.match(line)
            if m:
                cat = m.group(1).strip()
                status = m.group(2).strip().lower()
                reason = m.group(3).strip()
                if status in ['[x]', '[X]', 'x', 'X', '~', '[~]']:
                    continue
                elif status in ['[ ]', '']:
                    if reason:
                        excluded.append((cat, reason))
                    else:
                        missing.append(cat)
                else:
                    malformed.append((idx, line.strip(), f"Unrecognized status: {status}"))
            elif line.strip() and line.strip().startswith('|'):
                malformed.append((idx, line.strip(), "Malformed checklist entry"))
    return missing, excluded, malformed