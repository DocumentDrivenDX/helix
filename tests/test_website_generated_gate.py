"""Regression tests for the generated website drift gate."""
import subprocess
import tempfile
import unittest
from pathlib import Path


def drift_gate_exit_code(repo: Path) -> int:
    """Run the same porcelain drift test as tests/validate-website-generated.sh."""
    content = "docs/website/content/artifact-types"
    script = f"""
set -euo pipefail
porcelain="$(git status --porcelain -- {content})"
if [[ -n "$porcelain" ]]; then exit 1; fi
if ! git diff --quiet -- {content}; then exit 1; fi
exit 0
"""
    return subprocess.run(["bash", "-c", script], cwd=repo, check=False).returncode


class WebsiteGeneratedGateTests(unittest.TestCase):
    def test_untracked_generated_page_fails_porcelain_drift_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(
                ["git", "init", "-q", str(repo)],
                check=True,
                capture_output=True,
            )
            subprocess.run(
                ["git", "config", "user.email", "t@example.com"],
                cwd=repo,
                check=True,
                capture_output=True,
            )
            subprocess.run(
                ["git", "config", "user.name", "t"],
                cwd=repo,
                check=True,
                capture_output=True,
            )
            base = repo / "docs/website/content/artifact-types/frame"
            base.mkdir(parents=True)
            (base / "old-type.md").write_text("committed\n", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=repo, check=True, capture_output=True)
            subprocess.run(
                ["git", "commit", "-qm", "base"],
                cwd=repo,
                check=True,
                capture_output=True,
            )
            (base / "new-type.md").write_text("generated-untracked\n", encoding="utf-8")

            diff_only = subprocess.run(
                ["git", "diff", "--quiet", "--", "docs/website/content/artifact-types"],
                cwd=repo,
                check=False,
            )
            self.assertEqual(0, diff_only.returncode, "git diff ignores untracked generated pages")
            self.assertEqual(1, drift_gate_exit_code(repo))

    def test_compare_generated_sections_reports_missing_committed_page(self):
        from documentor.site import GENERATED_SITE_SECTIONS, _compare_generated_sections

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            committed = root / "content"
            fresh = root / "fresh"
            section = "artifact-types/frame"
            (fresh / section).mkdir(parents=True)
            (fresh / section / "new-type.md").write_text("page\n", encoding="utf-8")
            issues = _compare_generated_sections(committed, fresh, GENERATED_SITE_SECTIONS)
            self.assertTrue(any("new-type.md" in issue and "not committed" in issue for issue in issues))


if __name__ == "__main__":
    unittest.main()