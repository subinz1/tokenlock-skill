#!/usr/bin/env python3
"""
TokenLock - Zero-dependency static token drift and arbitrary CSS auditor.
"""

import os
import re
import sys
import json
import argparse
import shlex

STANDARD_SPACING_MAP = {
    0: '0', 1: 'px', 2: '0.5', 4: '1', 6: '1.5', 8: '2', 10: '2.5',
    12: '3', 14: '3.5', 16: '4', 20: '5', 24: '6', 28: '7', 32: '8',
    36: '9', 40: '10', 44: '11', 48: '12', 56: '14', 64: '16', 80: '20'
}

STANDARD_RADII_MAP = {
    0: 'none', 2: 'sm', 4: 'DEFAULT', 6: 'md', 8: 'lg', 12: 'xl',
    16: '2xl', 24: '3xl', 9999: 'full'
}

SPACING_PREFIXES = {
    'p', 'px', 'py', 'ps', 'pe', 'pt', 'pr', 'pb', 'pl',
    'm', 'mx', 'my', 'ms', 'me', 'mt', 'mr', 'mb', 'ml',
    'w', 'min-w', 'max-w', 'h', 'min-h', 'max-h',
    'gap', 'gap-x', 'gap-y', 'top', 'bottom', 'left', 'right',
    'inset', 'inset-x', 'inset-y', 'space-x', 'space-y',
}

ROUNDED_PREFIXES = {
    'rounded', 'rounded-t', 'rounded-r', 'rounded-b', 'rounded-l',
    'rounded-tl', 'rounded-tr', 'rounded-br', 'rounded-bl',
    'rounded-s', 'rounded-e', 'rounded-ss', 'rounded-se', 'rounded-ee', 'rounded-es',
}

HEX_REGEX = re.compile(r'(?<![a-zA-Z0-9_-])#([A-Fa-f0-9]{8}|[A-Fa-f0-9]{6}|[A-Fa-f0-9]{4}|[A-Fa-f0-9]{3})\b')
ARBITRARY_TAILWIND_REGEX = re.compile(r'\b([a-z0-9\-]+)-\[([^\]]+)\]')
URL_FRAGMENT_ATTR_REGEX = re.compile(r'(?:href|id|xlink:href|aria-controls|for)\s*=\s*["\']#?[a-zA-Z0-9_-]+["\']')
CSS_FRAGMENT_URL_REGEX = re.compile(r'''url\(\s*(["']?)\#[a-zA-Z0-9_-]+\1\s*\)''', re.IGNORECASE)
CSS_CUSTOM_PROPERTY_REGEX = re.compile(r'(?:^|[;{])\s*--[\w-]+\s*:[^;{}]*')

IGNORED_DIRS = {
    'node_modules', '.git', 'dist', 'build', '.dart_tool',
    '__pycache__', '.next', '.nuxt', '.svelte-kit', 'coverage'
}

SUPPORTED_EXTENSIONS = (
    '.tsx', '.jsx', '.ts', '.js', '.vue', '.svelte',
    '.astro', '.html', '.css', '.scss', '.sass', '.less', '.dart'
)

def find_nearest_token(val_px: int, token_map: dict):
    closest_key = min(token_map.keys(), key=lambda k: abs(k - val_px))
    return token_map[closest_key], closest_key

def scan_file(file_path: str):
    violations = []
    with open(file_path, 'r', encoding='utf-8') as f:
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
            replacement = None
            if raw_val.endswith('px'):
                try:
                    px_num = int(raw_val.replace('px', ''))
                    if prefix in SPACING_PREFIXES:
                        tok, tok_px = find_nearest_token(px_num, STANDARD_SPACING_MAP)
                        suggestion = f"{prefix}-{tok} ({tok_px}px)"
                        replacement = f"{prefix}-{tok}"
                    elif prefix in ROUNDED_PREFIXES:
                        tok, tok_px = find_nearest_token(px_num, STANDARD_RADII_MAP)
                        suffix = "" if tok == 'DEFAULT' else f"-{tok}"
                        suggestion = f"{prefix}{suffix} ({tok_px}px)"
                        replacement = f"{prefix}{suffix}"
                except ValueError:
                    pass

            violations.append({
                'file': file_path,
                'line': idx,
                'column': match.start() + 1,
                'type': 'arbitrary_bracket',
                'offender': match.group(0),
                'suggestion': suggestion or 'Use design system token',
                'replacement': replacement,
            })

        # Check for hardcoded hex codes (ignore CSS variables and URL fragment attributes like href="#...")
        masked_line = URL_FRAGMENT_ATTR_REGEX.sub('', line)
        masked_line = CSS_FRAGMENT_URL_REGEX.sub('', masked_line)
        if file_path.endswith(('.css', '.scss', '.sass', '.less')):
            masked_line = CSS_CUSTOM_PROPERTY_REGEX.sub('', masked_line)
        for match in HEX_REGEX.finditer(masked_line):
            hex_code = match.group(0)
            violations.append({
                'file': file_path,
                'line': idx,
                'type': 'hardcoded_hex',
                'offender': hex_code,
                'suggestion': 'Use semantic theme color (e.g. text-foreground, bg-primary, var(--ink))',
                'replacement': None,
            })

    return violations

def autofix_file(file_path: str, violations: list):
    fixable = [v for v in violations if v.get('replacement') and v.get('offender')]
    if not fixable:
        return 0

    with open(file_path, 'r', encoding='utf-8', newline='') as f:
        lines = f.readlines()

    fixed_count = 0
    for v in sorted(fixable, key=lambda item: (item['line'], item.get('column', 0)), reverse=True):
        index = v['line'] - 1
        if not 0 <= index < len(lines):
            continue
        start = v.get('column', 0) - 1
        if start < 0 or lines[index][start:start + len(v['offender'])] != v['offender']:
            continue
        lines[index] = lines[index][:start] + v['replacement'] + lines[index][start + len(v['offender']):]
        fixed_count += 1

    with open(file_path, 'w', encoding='utf-8', newline='') as f:
        f.writelines(lines)

    return fixed_count

def install_git_hook(repo_dir: str = '.'):
    hook_dir = os.path.join(repo_dir, '.git', 'hooks')
    if not os.path.isdir(hook_dir):
        print(f"Error: '.git/hooks' directory not found in '{repo_dir}'. Is this a git repository?")
        return False

    hook_path = os.path.join(hook_dir, 'pre-commit')
    hook_script = f"""#!/bin/sh
# TokenLock Pre-commit Hook: Enforce design system token compliance
echo "🔒 TokenLock: Verifying design tokens..."
python3 {shlex.quote(os.path.abspath(__file__))} --path .
if [ $? -ne 0 ]; then
  echo "\\n❌ TokenLock: Token drift detected. Fix arbitrary values or run with --fix."
  exit 1
fi
"""
    try:
        with open(hook_path, 'x', encoding='utf-8') as f:
            f.write(hook_script)
    except FileExistsError:
        print(f"Error: '{hook_path}' already exists; leaving it unchanged.")
        return False
    os.chmod(hook_path, 0o755)
    print(f"✅ TokenLock: Successfully installed git pre-commit hook to '{hook_path}'")
    return True

def parse_args():
    parser = argparse.ArgumentParser(description="TokenLock - Design System Token Auditor")
    parser.add_argument('target_path', nargs='?', default=None, help="File or directory to audit (default: current directory)")
    parser.add_argument('--path', default=None, help="Alternative flag for path")
    parser.add_argument('--json', action='store_true', help="Output as JSON")
    parser.add_argument('--fix', action='store_true', help="Automatically replace arbitrary bracket values with nearest standard tokens")
    parser.add_argument('--no-color', action='store_true', help="Disable colored output")
    parser.add_argument('--install-hook', action='store_true', help="Install automated git pre-commit hook")
    return parser.parse_args()

class Style:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

def color(text: str, *styles: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    return "".join(styles) + text + Style.RESET

def main():
    args = parse_args()
    target = args.path or args.target_path or '.'
    use_color = not args.no_color and sys.stdout.isatty() and 'NO_COLOR' not in os.environ

    if args.install_hook:
        success = install_git_hook(target)
        sys.exit(0 if success else 1)

    if not os.path.exists(target):
        print(f"Error: path does not exist: {target}", file=sys.stderr)
        sys.exit(2)

    all_violations = []

    try:
        if os.path.isfile(target):
            all_violations.extend(scan_file(target))
        else:
            for root, dirs, files in os.walk(target):
                dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
                for f in files:
                    if f.endswith(SUPPORTED_EXTENSIONS):
                        file_path = os.path.join(root, f)
                        all_violations.extend(scan_file(file_path))
    except (OSError, UnicodeError) as exc:
        print(f'Error: cannot scan source: {exc}', file=sys.stderr)
        sys.exit(2)

    # Auto-fix flow
    fixable = [v for v in all_violations if v.get('replacement')]
    should_fix = args.fix

    if not should_fix and fixable and sys.stdin.isatty() and not args.json and 'CI' not in os.environ:
        prompt = color(f"\n💡 TokenLock: Found {len(fixable)} auto-fixable violation(s). Apply fixes now? [Y/n]: ", Style.BOLD, Style.CYAN, enabled=use_color)
        try:
            choice = input(prompt).strip().lower()
            if choice in ('', 'y', 'yes'):
                should_fix = True
        except (EOFError, KeyboardInterrupt):
            print()

    if should_fix and all_violations:
        by_file = {}
        for v in all_violations:
            by_file.setdefault(v['file'], []).append(v)
        
        total_fixed = 0
        for fpath, viols in by_file.items():
            fixed = autofix_file(fpath, viols)
            if fixed > 0:
                total_fixed += fixed
                print(
                    color(f"🔧 Fixed {fixed} token violation(s) in {fpath}", Style.GREEN, enabled=use_color),
                    file=sys.stderr if args.json else sys.stdout,
                )

        # Rescan after fixes
        all_violations = []
        if os.path.isfile(target):
            all_violations.extend(scan_file(target))
        else:
            for root, dirs, files in os.walk(target):
                dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
                for f in files:
                    if f.endswith(SUPPORTED_EXTENSIONS):
                        file_path = os.path.join(root, f)
                        all_violations.extend(scan_file(file_path))

    if args.json:
        print(json.dumps(all_violations, indent=2))
        sys.exit(1 if all_violations else 0)

    if not all_violations:
        header = color("🔒 TokenLock: No matching token-drift patterns detected.", Style.BOLD, Style.GREEN, enabled=use_color)
        print(f"\n{header}\n")
        sys.exit(0)

    header = color(f"\n🚨 TokenLock: Found {len(all_violations)} design token drift violation(s):", Style.BOLD, Style.RED, enabled=use_color)
    print(f"{header}\n")

    for v in all_violations:
        loc = color(f"{v['file']}:{v['line']}", Style.BOLD, Style.WHITE, enabled=use_color)
        offender = color(v['offender'], Style.RED, Style.BOLD, enabled=use_color)
        suggestion = color(v['suggestion'], Style.GREEN, enabled=use_color)
        print(f"  • {loc}")
        print(f"    Offender  : {offender} ({v['type']})")
        print(f"    Suggestion: {suggestion}\n")

    sys.exit(1)

if __name__ == '__main__':
    main()
