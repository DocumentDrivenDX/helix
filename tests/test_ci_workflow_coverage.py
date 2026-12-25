#!/usr/bin/env python3
"""CI hardening: PR Test job must run the full root just test aggregate; website workflows must watch concerns and modes."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEST_YML = ROOT / ".github/workflows/test.yml"
WEBSITE_YML = ROOT / ".github/workflows/website.yml"
PAGES_YML = ROOT / ".github/workflows/pages.yml"

JUSTFILE = ROOT / "justfile"
JUST_TEST_LANES = re.compile(r"^test:\s*(.+)$", re.M)


def test_job_section(text: str) -> str:
    """Body of the `test:` job (first matching job named test under jobs:)."""
    m = re.search(r"\n  test:\n(.*?)(?=\n  [a-z][a-z0-9-]+:\n)", text, re.S)
    if not m:
        raise AssertionError("test.yml: no `test:` job found")
    return m.group(1)


class CiWorkflowCoverage(unittest.TestCase):
    def test_pr_test_job_runs_root_just_test(self):
        body = test_job_section(TEST_YML.read_text(encoding="utf-8"))
        self.assertRegex(
            body,
            r"just test\b",
            "PR Test job must run the root `just test` aggregate (all validation lanes)",
        )

    def test_website_workflow_watches_concerns_modes_and_skill(self):
        text = WEBSITE_YML.read_text(encoding="utf-8")
        for needle in (
            "workflows/concerns/**",
            "workflows/modes/**",
            "skills/helix/SKILL.md",
        ):
            self.assertIn(needle, text, f"website.yml paths must include {needle!r}")

    def test_pages_deploy_filter_matches_concerns_and_modes(self):
        text = PAGES_YML.read_text(encoding="utf-8")
        m = re.search(r"site='(\^.*?)(?:'|\$\{)", text, re.S)
        self.assertIsNotNone(m, "pages.yml: deploy site regex not found")
        site_re = re.compile(m.group(1))
        samples = (
            "workflows/concerns/auth/authorization.md",
            "workflows/modes/frame.md",
            "workflows/activities/01-frame/artifacts/prd/meta.yml",
        )
        for path in samples:
            self.assertRegex(
                path,
                site_re,
                f"pages deploy filter must match site input {path!r}",
            )

    def test_root_just_test_includes_documented_lanes(self):
        """Guardrail: lanes named in just test must stay wired when CI runs just test."""
        just_text = JUSTFILE.read_text(encoding="utf-8")
        m = JUST_TEST_LANES.search(just_text)
        self.assertIsNotNone(m, "justfile: missing `test:` aggregate")
        lanes = set(m.group(1).split())
        required = {
            "test-align-check",
            "test-ux-governance",
            "test-profiles",
            "test-plugin-catalog-resolution",
            "test-surface-leakage",
            "test-microsite-doctrine",
            "test-context-digests",
            "test-deck-render",
            "test-eval-checks",
            "test-genie-install-safety",
            "test-refresh",
        }
        self.assertTrue(required <= lanes, f"just test missing lanes: {required - lanes}")


if __name__ == "__main__":
    unittest.main()