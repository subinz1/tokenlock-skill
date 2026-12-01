#!/usr/bin/env python3
"""
TokenLock - Zero-dependency static token drift and arbitrary CSS auditor.
"""

import os
import re
import sys
import json
import argparse

STANDARD_SPACING_MAP = {
    0: '0', 1: 'px', 2: '0.5', 4: '1', 6: '1.5', 8: '2', 10: '2.5',
    12: '3', 14: '3.5', 16: '4', 20: '5', 24: '6', 28: '7', 32: '8',
    36: '9', 40: '10', 44: '11', 48: '12', 56: '14', 64: '16', 80: '20'
}

STANDARD_RADII_MAP = {
    0: 'none', 2: 'sm', 4: 'DEFAULT', 6: 'md', 8: 'lg', 12: 'xl',
    16: '2xl', 24: '3xl', 9999: 'full'
}

HEX_REGEX = re.compile(r'#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})\b')
ARBITRARY_TAILWIND_REGEX = re.compile(r'\b([a-z0-9\-]+)-\[([^\]]+)\]')

def find_nearest_token(val_px: int, token_map: dict):
    closest_key = min(token_map.keys(), key=lambda k: abs(k - val_px))
    return token_map[closest_key], closest_key

def scan_file(file_path: str):
    violations = []
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    for idx, line in enumerate(lines, 1):
        # Skip theme definition files or comments
        if 'tailwind.config' in file_path or 'theme.' in file_path:
            continue
        if line.strip().startswith('//') or line.strip().startswith('/*'):
            continue

        # Check for arbitrary Tailwind bracket values
        for match in ARBITRARY_TAILWIND_REGEX.finditer(line):
            prefix = match.group(1)
            raw_val = match.group(2)
            
            suggestion = None
            if raw_val.endswith('px'):
                try:
                    px_num = int(raw_val.replace('px', ''))
                    if prefix.startswith('p') or prefix.startswith('m') or prefix.startswith('w') or prefix.startswith('h') or prefix.startswith('gap'):
                        tok, tok_px = find_nearest_token(px_num, STANDARD_SPACING_MAP)
                        suggestion = f"{prefix}-{tok} ({tok_px}px)"
                    elif 'rounded' in prefix:
                        tok, tok_px = find_nearest_token(px_num, STANDARD_RADII_MAP)
                        suggestion = f"rounded-{tok}"
                except ValueError:
                    pass

            violations.append({
                'file': file_path,
                'line': idx,
                'type': 'arbitrary_bracket',
                'offender': match.group(0),
                'suggestion': suggestion or 'Use design system token',
            })

        # Check for hardcoded hex codes
        if not file_path.endswith('.css') or not (':root' in line or '--' in line):
            for match in HEX_REGEX.finditer(line):
                hex_code = match.group(0)
                violations.append({
                    'file': file_path,
                    'line': idx,
                    'type': 'hardcoded_hex',
                    'offender': hex_code,
                    'suggestion': 'Use semantic theme color (e.g. text-foreground, bg-primary)',
                })

    return violations

def main():
    parser = argparse.ArgumentParser(description="TokenLock - Design System Token Auditor")
    parser.add_argument('--path', default='.', help="File or directory to audit")
    parser.add_argument('--json', action='store_true', help="Output as JSON")
    args = parser.parse_args()

    target = args.path
    all_violations = []

    if os.path.isfile(target):
        all_violations.extend(scan_file(target))
    else:
        for root, dirs, files in os.walk(target):
            # Ignore node_modules, .git, dist, build
            dirs[:] = [d for d in dirs if d not in {'node_modules', '.git', 'dist', 'build', '.dart_tool'}]
            for f in files:
                if f.endswith(('.tsx', '.jsx', '.vue', '.svelte', '.html', '.css', '.dart')):
                    file_path = os.path.join(root, f)
                    all_violations.extend(scan_file(file_path))

    if args.json:
        print(json.dumps(all_violations, indent=2))
        sys.exit(1 if all_violations else 0)

    if not all_violations:
        print("🔒 TokenLock: Zero token drift detected! Your code conforms strictly to design tokens.")
        sys.exit(0)

    print(f"\n🚨 TokenLock: Found {len(all_violations)} design token drift violations:\n")
    for v in all_violations:
        print(f"  • {v['file']}:{v['line']}")
        print(f"    Offender  : {v['offender']} ({v['type']})")
        print(f"    Suggestion: {v['suggestion']}\n")

    sys.exit(1)

if __name__ == '__main__':
    main()
