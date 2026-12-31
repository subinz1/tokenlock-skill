import unittest
import os
import sys

# Add scripts directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from tokenlock import scan_file, find_nearest_token, STANDARD_SPACING_MAP, STANDARD_RADII_MAP

class TestTokenLock(unittest.TestCase):
    def setUp(self):
        self.fixtures_dir = os.path.join(os.path.dirname(__file__), '..', 'fixtures')
        self.sloppy_file = os.path.join(self.fixtures_dir, 'sloppy_component.tsx')
        self.locked_file = os.path.join(self.fixtures_dir, 'locked_component.tsx')

    def test_find_nearest_spacing_token(self):
        # 14px should map to 3.5 (14px)
        tok, px = find_nearest_token(14, STANDARD_SPACING_MAP)
        self.assertEqual(tok, '3.5')
        self.assertEqual(px, 14)

        # 13px should map to 3 (12px) or 3.5 (14px)
        tok, px = find_nearest_token(13, STANDARD_SPACING_MAP)
        self.assertIn(tok, ['3', '3.5'])

        # 7px is equidistant (1px) between 6px (1.5) and 8px (2)
        tok, px = find_nearest_token(7, STANDARD_SPACING_MAP)
        self.assertIn(tok, ['1.5', '2'])

    def test_find_nearest_radii_token(self):
        # 9px should map to lg (8px)
        tok, px = find_nearest_token(9, STANDARD_RADII_MAP)
        self.assertEqual(tok, 'lg')

        # 5px should map to md (6px) or DEFAULT (4px)
        tok, px = find_nearest_token(5, STANDARD_RADII_MAP)
        self.assertIn(tok, ['md', 'DEFAULT'])

    def test_scans_sloppy_component_finds_violations(self):
        violations = scan_file(self.sloppy_file)
        self.assertTrue(len(violations) >= 5, f"Expected at least 5 violations, got {len(violations)}")
        
        # Verify arbitrary bracket violations detected
        bracket_violations = [v for v in violations if v['type'] == 'arbitrary_bracket']
        self.assertTrue(len(bracket_violations) > 0)

        # Verify hardcoded hex violations detected
        hex_violations = [v for v in violations if v['type'] == 'hardcoded_hex']
        self.assertTrue(len(hex_violations) > 0)

    def test_scans_locked_component_zero_violations(self):
        violations = scan_file(self.locked_file)
        self.assertEqual(len(violations), 0, f"Expected 0 violations for locked component, got {len(violations)}")

    def test_ignores_html_fragment_and_id_hashes(self):
        import tempfile
        with tempfile.NamedTemporaryFile('w', suffix='.tsx', delete=False) as f:
            f.write('<a href="#nav" id="def" aria-controls="#tab-panel">Click</a>\n')
            temp_path = f.name
        try:
            violations = scan_file(temp_path)
            self.assertEqual(len(violations), 0, f"Expected 0 violations for anchor tags, got {len(violations)}")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_css_variables_do_not_hide_other_hardcoded_colors(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'styles.css'
            source.write_text(':root { --brand: #123456; color: #abcdef; }\n'
                              '.card { color: var(--brand); background: #112233; }\n')
            self.assertEqual([v['offender'] for v in scan_file(str(source))],
                             ['#abcdef', '#112233'])

    def test_fragment_urls_are_not_mistaken_for_colors(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'component.html'
            source.write_text('<a href = "#abc">link</a>\n'
                              '<div style="filter: url(#abcdef); color: #123456"></div>\n')
            self.assertEqual([v['offender'] for v in scan_file(str(source))], ['#123456'])

    def test_autofix_replaces_arbitrary_brackets(self):
        import tempfile
        from tokenlock import autofix_file
        with tempfile.NamedTemporaryFile('w', suffix='.tsx', delete=False) as f:
            f.write('<div className="p-[14px] rounded-[8px]" />\n')
            temp_path = f.name
        try:
            violations = scan_file(temp_path)
            self.assertEqual(len(violations), 2)
            fixed_count = autofix_file(temp_path, violations)
            self.assertEqual(fixed_count, 2)
            # Re-read file
            with open(temp_path, 'r') as f:
                content = f.read()
            self.assertIn('p-3.5', content)
            self.assertIn('rounded-lg', content)
            self.assertNotIn('p-[14px]', content)
            self.assertNotIn('rounded-[8px]', content)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_autofix_preserves_directional_rounded_utilities(self):
        import tempfile
        from pathlib import Path
        from tokenlock import autofix_file
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'component.tsx'
            source.write_text('<div className="rounded-t-[8px] rounded-bl-[12px] hover:rounded-s-[6px] rounded-t-[4px]" />\n')
            self.assertEqual(autofix_file(str(source), scan_file(str(source))), 4)
            self.assertEqual(
                source.read_text(),
                '<div className="rounded-t-lg rounded-bl-xl hover:rounded-s-md rounded-t" />\n',
            )

    def test_autofix_leaves_unrecognized_utility_prefixes_unchanged(self):
        import tempfile
        from pathlib import Path
        from tokenlock import autofix_file
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'component.tsx'
            source.write_text('<div className="mask-[14px] prose-[14px] rounded-custom-[14px] m-[14px] max-w-[14px] hover:p-[14px]" />\n')
            self.assertEqual(autofix_file(str(source), scan_file(str(source))), 3)
            self.assertEqual(
                source.read_text(),
                '<div className="mask-[14px] prose-[14px] rounded-custom-[14px] m-3.5 max-w-3.5 hover:p-3.5" />\n',
            )

    def test_hook_installation_preserves_existing_hook(self):
        import tempfile
        from pathlib import Path
        from tokenlock import install_git_hook
        with tempfile.TemporaryDirectory() as directory:
            hooks = Path(directory) / '.git' / 'hooks'
            hooks.mkdir(parents=True)
            self.assertTrue(install_git_hook(directory))
            hook = hooks / 'pre-commit'
            original = hook.read_text()
            self.assertIn(os.path.abspath(__import__('tokenlock').__file__), original)
            self.assertFalse(install_git_hook(directory))
            self.assertEqual(hook.read_text(), original)

    def test_autofix_changes_only_reported_occurrences(self):
        import tempfile
        from pathlib import Path
        from tokenlock import autofix_file
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'component.tsx'
            source.write_text('// Keep p-[14px] in this example\n<div className="p-[14px] p-[14px]" />\n')
            violations = scan_file(str(source))
            self.assertEqual(autofix_file(str(source), violations), 2)
            self.assertEqual(source.read_text(), '// Keep p-[14px] in this example\n<div className="p-3.5 p-3.5" />\n')

    def test_autofix_preserves_windows_line_endings(self):
        import tempfile
        from pathlib import Path
        from tokenlock import autofix_file
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'component.tsx'
            source.write_bytes(b'<div className="p-[14px]" />\r\n')
            autofix_file(str(source), scan_file(str(source)))
            self.assertEqual(source.read_bytes(), b'<div className="p-3.5" />\r\n')

    def test_fix_with_json_emits_only_machine_readable_findings(self):
        import json
        import subprocess
        import tempfile
        from pathlib import Path
        script = os.path.abspath(__import__('tokenlock').__file__)
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / 'component.tsx'
            source.write_text('<div className="p-[14px] mask-[14px]" />\n')
            result = subprocess.run(
                [sys.executable, script, '--path', str(source), '--fix', '--json'],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn('Fixed 1 token violation', result.stderr)
            self.assertEqual(source.read_text(), '<div className="p-3.5 mask-[14px]" />\n')
            self.assertEqual([item['offender'] for item in json.loads(result.stdout)], ['mask-[14px]'])

    def test_missing_target_does_not_pass(self):
        import subprocess
        script = os.path.abspath(__import__('tokenlock').__file__)
        result = subprocess.run([sys.executable, script, '/missing-target-xyz'],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('path does not exist', result.stderr)

    def test_unreadable_source_stops_autofix_before_writing(self):
        import subprocess
        import tempfile
        from pathlib import Path
        script = os.path.abspath(__import__('tokenlock').__file__)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            good = root / 'good.tsx'
            good.write_text('<div className="p-[14px]" />\n')
            (root / 'broken.tsx').write_bytes(b'\xff')
            result = subprocess.run([sys.executable, script, directory, '--fix'],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn('cannot scan source', result.stderr)
            self.assertEqual(good.read_text(), '<div className="p-[14px]" />\n')

if __name__ == '__main__':
    unittest.main()
