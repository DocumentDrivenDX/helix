"""Real artifact-validator and concern-propagation positive/negative controls."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import refresh_context_digests as digests

VALIDATOR = ROOT / 'skills/helix/scripts/validate-instance.py'
STP = ROOT / 'workflows/activities/03-test/artifacts/story-test-plan/example.md'
UX_FIXTURES = ROOT / 'tests/fixtures/validate-instance/ux'
PATTERNS = ('navigation', 'keyboard-overlays', 'async-actions', 'forms', 'data-states', 'destructive-actions')


class UXGovernanceTests(unittest.TestCase):
    def validate(self, body, kind='story-test-plan'):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'instance.md'
            path.write_text(body)
            result = subprocess.run([sys.executable, str(VALIDATOR), str(path), '--catalog', str(ROOT / 'workflows'), '--type', kind, '--format', 'json'], capture_output=True, text=True)
            self.assertTrue(result.stdout.strip(), result.stderr)
        return result.returncode, json.loads(result.stdout)

    def body(self, covered=True, ac='US-001-AC1'):
        original = STP.read_text()
        coverage = '\n## UX Coverage\n\n| Pattern | Disposition | AC IDs or Reason |\n|---|---|---|\n'
        for pattern in PATTERNS:
            if covered and pattern in ('navigation', 'keyboard-overlays'):
                coverage += f'| {pattern} | covered | {ac} |\n'
            else:
                coverage += f'| {pattern} | not-applicable | No {pattern} in this slice |\n'
        return original + coverage

    def assert_ux_failure(self, body):
        code, report = self.validate(body)
        self.assertEqual(code, 1, report)
        self.assertTrue(any(f['check'] == 'ux_coverage' and f['severity'] == 'blocking' for f in report['findings']), report)

    def test_legacy_omission_stays_structurally_valid(self):
        self.assertEqual(self.validate(STP.read_text())[0], 0)

    def test_covered_and_no_ui_dispositions_pass(self):
        for covered in (True, False):
            with self.subTest(covered=covered):
                code, report = self.validate(self.body(covered))
                self.assertEqual(code, 0, report)

    def test_missing_each_pattern_fails(self):
        for pattern in PATTERNS:
            with self.subTest(pattern=pattern):
                self.assert_ux_failure('\n'.join(line for line in self.body().splitlines() if not line.startswith(f'| {pattern} |')))

    def test_duplicate_section_and_rows_fail(self):
        body = self.body()
        self.assert_ux_failure(body + '\n## UX Coverage\n')
        self.assert_ux_failure(body + '| forms | not-applicable | No form here |\n')

    def test_unknown_disposition_and_pattern_fail(self):
        self.assert_ux_failure(self.body().replace('| navigation | covered |', '| navigation | passed |'))
        self.assert_ux_failure(self.body().replace('| navigation | covered |', '| invented | covered |'))

    def test_empty_exclusion_reason_fails(self):
        for value in ('', 'N/A', '-'):
            self.assert_ux_failure(self.body(False).replace('No forms in this slice', value))

    def test_invalid_covered_ids_fail(self):
        for value in ('some test', ''):
            body = self.body()
            row = next(line for line in body.splitlines() if line.startswith('| navigation |'))
            altered = '| navigation | covered | ' + value + ' |'
            self.assert_ux_failure(body.replace(row, altered))

    def test_well_formed_ac_id_passes_without_a_mapping_table(self):
        body = self.body()
        row = next(line for line in body.splitlines() if line.startswith('| navigation |'))
        code, report = self.validate(body.replace(row, '| navigation | covered | US-999-AC99 |'))
        self.assertEqual(code, 0, report)

    def test_design_without_page_navigation_needs_reason(self):
        body = (ROOT / 'workflows/activities/02-design/artifacts/design-system/example-packaged.md').read_text()
        body = body.replace('aria-current', 'current-state')
        code, report = self.validate(body, 'design-system')
        self.assertEqual(code, 1, report)
        code, report = self.validate(body + '\nPage navigation: not-applicable; Embedded single-surface view has no routes\n', 'design-system')
        self.assertEqual(code, 0, report)

    def test_duplicate_covered_ids_fail(self):
        body = self.body()
        row = next(line for line in body.splitlines() if line.startswith('| navigation |'))
        self.assert_ux_failure(body.replace(row, '| navigation | covered | US-001-AC1, US-001-AC1 |'))

    def test_multiple_ac_ids_pass(self):
        body = self.body()
        row = next(line for line in body.splitlines() if line.startswith('| navigation |'))
        code, report = self.validate(body.replace(row, '| navigation | covered | US-001-AC1, US-001-AC2 |'))
        self.assertEqual(code, 0, report)

    def test_local_and_packaged_design_examples_pass(self):
        for name in ('example.md', 'example-packaged.md'):
            code, report = self.validate((ROOT / 'workflows/activities/02-design/artifacts/design-system' / name).read_text(), 'design-system')
            self.assertEqual(code, 0, report)

    def test_new_ux_types_are_optional_and_examples_pass(self):
        for activity, kind in (('01-frame', 'user-journey-map'), ('02-design', 'user-flow'), ('02-design', 'wireframe')):
            with self.subTest(kind=kind):
                directory = ROOT / 'workflows/activities' / activity / 'artifacts' / kind
                self.assertIn('optional: true', (directory / 'meta.yml').read_text())
                code, report = self.validate((directory / 'example.md').read_text(), kind)
                self.assertEqual(code, 0, report)

    def test_optional_section_fixtures_pass(self):
        sections = {
            'research-plan': '## Findings', 'principles': '## Experience Principles',
            'prd': '### User Needs', 'feature-specification': '## Task Model',
            'solution-design': '### Experience Traceability', 'adr': '## Validation',
            'design-system': '### Destinations by Size Class', 'story-test-plan': '## Journey Scenarios',
            'metrics-dashboard': '## Journey Funnels',
        }
        for kind, heading in sections.items():
            with self.subTest(kind=kind):
                body = (UX_FIXTURES / f'{kind}.md').read_text()
                self.assertIn(heading, body)
                code, report = self.validate(body, kind)
                self.assertEqual(code, 0, report)

    def test_findings_claim_needs_source(self):
        body = (UX_FIXTURES / 'research-plan.md').read_text()
        row = next(line for line in body.splitlines() if line.startswith('| A renamed column'))
        cells = row.split('|')
        cells[2] = ' '
        code, report = self.validate(body.replace(row, '|'.join(cells)), 'research-plan')
        self.assertEqual(code, 1, report)
        self.assertTrue(any('Source' in f['message'] and f['severity'] == 'blocking' for f in report['findings']), report)
        legacy = body[:body.index('## Findings')] + body[body.index('## Completion Criteria'):]
        self.assertEqual(self.validate(legacy, 'research-plan')[0], 0)

    def test_findings_source_column_is_read_by_header(self):
        body = (UX_FIXTURES / 'research-plan.md').read_text()
        start, end = body.index('### Claims'), body.index('## Completion Criteria')

        def with_findings(text):
            return self.validate(body[:start] + text + '\n' + body[end:], 'research-plan')

        def source_failure(report):
            return any(f['check'] == 'findings_sources' and f['severity'] == 'blocking' for f in report['findings'])

        claims = '### Claims\n\n| Claim | {} | Basis |\n|---|---|---|\n| Renamed columns break imports | {} | Observed in 4 of 6 sessions |\n'
        code, report = self.validate(body[:start] + '### Claims\n\n| Claim | Basis | Confidence |\n|---|---|---|\n'
                                     '| Renamed columns break imports | Observed in 4 of 6 sessions | medium |\n\n' + body[end:], 'research-plan')
        self.assertEqual(code, 1, report)
        self.assertTrue(source_failure(report), report)
        reordered = '### Claims\n\n| Claim | Basis | Source |\n|---|---|---|\n| Renamed columns break imports | Observed in 4 of 6 sessions | {} |\n'
        code, report = with_findings(reordered.format(' '))
        self.assertEqual(code, 1, report)
        self.assertTrue(source_failure(report), report)
        self.assertEqual(with_findings(reordered.format('P1–P6, sessions 1–6'))[0], 0)
        unrelated = claims.format('Source', 'P1–P6') + '\n### Sessions\n\n| Session | Notes |\n|---|---|\n| 1 | |\n'
        code, report = with_findings(unrelated)
        self.assertEqual(code, 0, report)

    def test_scope_amendments_need_date_and_answer(self):
        body = (UX_FIXTURES / 'research-plan.md').read_text()
        at = body.index('## Research Methods')

        def amend(rows):
            table = '## Scope Amendments\n\n| Date | Request | Answered By |\n|---|---|---|\n' + rows + '\n'
            return self.validate(body[:at] + table + body[at:], 'research-plan')

        def failures(report):
            return [f for f in report['findings'] if f['check'] == 'scope_amendments' and f['severity'] == 'blocking']

        self.assertEqual(self.validate(body, 'research-plan')[0], 0)
        code, report = amend('| 2026-12-18 | Add CI runner hosting | Question 3 |\n')
        self.assertEqual((code, failures(report)), (0, []), report)
        code, report = amend('| last week | Add CI runner hosting | - |\n')
        self.assertEqual(code, 1, report)
        self.assertEqual(len(failures(report)), 2, report)
        code, report = self.validate(body[:at] + '## Scope Amendments\n\nNone yet.\n\n' + body[at:], 'research-plan')
        self.assertTrue(failures(report), report)

    def test_ux_coverage_evidence_column_is_optional(self):
        body = (UX_FIXTURES / 'story-test-plan.md').read_text()
        lines = body.splitlines()
        start = lines.index('## UX Coverage')
        without = lines[:start] + ['|'.join(line.split('|')[:4]) + '|' if line.startswith('|') else line for line in lines[start:]]
        self.assertEqual(self.validate('\n'.join(without) + '\n')[0], 0)
        self.assert_ux_failure('\n'.join(line for line in lines if not line.startswith('| forms |')) + '\n')

    def digest(self, selected, area='ui'):
        library = digests.build_concern_library(ROOT, selected, {})
        body, _ = digests.build_digest({'title': 'Bounded UX change', 'description': 'Test authority', 'acceptance': 'Exercise behavior', 'labels': [f'area:{area}']}, principles=[], library=library, root=ROOT)
        return body, library

    def test_existing_and_packaged_adapters_compose_baseline_without_other_kit(self):
        for selected in ('ux-radix', 'packaged-design-system', 'databricks-appkit-ui'):
            with self.subTest(selected=selected):
                body, library = self.digest([selected])
                self.assertIn('ux-interaction-patterns', library)
                self.assertIn('ux-interaction-patterns', body)
                self.assertIn('STP UX Coverage', body)
                self.assertIn('running system', body)
                if selected == 'packaged-design-system':
                    self.assertNotIn('ux-radix', library)
                    self.assertIn('installed-version documentation', body)
                    self.assertIn('quality checks', body)
                api, _ = self.digest([selected], 'api')
                self.assertNotIn('<concerns>', api)
        body, library = self.digest([])
        self.assertNotIn('ux-interaction-patterns', library)

    def test_realistic_packaged_selection_survives_compact_digest(self):
        selected = ['typescript-bun', 'react-nextjs', 'a11y-wcag-aa', 'testing', 'verification', 'packaged-design-system']
        for explicit_baseline in (False, True):
            with self.subTest(explicit_baseline=explicit_baseline):
                names = selected + (['ux-interaction-patterns'] if explicit_baseline else [])
                library = digests.build_concern_library(ROOT, names, {'packaged-design-system': ['Scope Records route; reviewed audit exception expires after packaged design system upgrade']})
                body, _ = digests.build_digest({'title': 'Packaged records view', 'description': 'Design authority', 'acceptance': 'Exercise behavior', 'labels': ['area:frontend']}, principles=[], library=library, root=ROOT)
                self.assertIn('ux-interaction-patterns | packaged-design-system', body)
                self.assertIn('installed-version documentation', body)
                self.assertIn('quality checks', body)
                self.assertIn('Scope Records route', body)

    def test_catalog_floor_packages_both_concerns_and_evidence_reference(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'references'
            subprocess.run([sys.executable, str(ROOT / 'scripts/sync_references.py'), str(target)], check=True, capture_output=True, text=True)
            for name in ('ux-interaction-patterns', 'packaged-design-system'):
                self.assertTrue((target / 'concerns' / name / 'practices.md').is_file())
            self.assertTrue((target / 'references/ux-evidence.md').is_file())
            self.assertTrue((target / 'references/ux-walkthrough.md').is_file())
            for template in (
                'usability-facilitator-script.md',
                'usability-consent.md',
                'usability-observation-sheet.md',
            ):
                self.assertTrue((target / 'templates' / template).is_file())


if __name__ == '__main__':
    unittest.main()
