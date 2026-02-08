#!/usr/bin/env python3
"""
Category: testing, utilities
"""
import glob

# Supported language patterns
language_patterns = {
    'Python': '*.py',
    'JavaScript': '*.js',
    'TypeScript': '*.ts',
    'Java': '*.java',
    'Go': '*.go',
    'Ruby': '*.rb'
}

def get_test_category_map(test_dir, relevant_categories, logger=None):
    test_category_map = {cat: {lang: [] for lang in language_patterns} for cat in relevant_categories}
    for lang, pattern in language_patterns.items():
        for test_file in glob.glob(f'{test_dir}/test_*{pattern}'):
            try:
                with open(test_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                for cat in relevant_categories:
                    tag = f'# category: {cat}' if lang == 'Python' else f'// category: {cat}'
                    if tag in content:
                        test_category_map[cat][lang].append(test_file)
            except Exception as e:
                if logger:
                    logger.error(f"Failed to scan {test_file} for tags: {e}")
    return test_category_map