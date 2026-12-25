"""Tests for the deterministic acceptance-citation floor of helix_align_check.py.

Requirement authority: FEAT-016 AC1; FEAT-010 FR-6 (`@covers` citation tag).
Not covered: FEAT-016 AC2-AC4 (ratchet, resolution, PRD claims) and the
UNCITED_COVERAGE classification; the script emits only NO_CITATION and leaves
that classification to the model.
"""
from pathlib import Path
import contextlib
import importlib.util
import io
import json
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "helix_align_check", ROOT / "scripts" / "helix_align_check.py")
align = importlib.util.module_from_spec(spec)
spec.loader.exec_module(align)

STORY = "# US-001 Story\n\n**Feature**: FEAT-001\n\n- US-001-AC1 first\n- US-001-AC2 second\n"


def make_tree(root, covers_line):
    stories = root / "docs" / "helix" / "01-frame" / "user-stories"
    stories.mkdir(parents=True)
    (stories / "US-001-sample.md").write_text(STORY)
    if covers_line is not None:
        (root / "tests").mkdir()
        (root / "tests" / "sample_test.py").write_text(covers_line)
    return root / "docs" / "helix"


def ac_findings(report):
    return [f for f in report["findings"] if f["check"] == "ac-citation"]


class AlignCheckCitationTests(unittest.TestCase):
    def run_check(self, covers_line):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        docs = make_tree(root, covers_line)
        return docs, root, align.run(docs, root)

    def test_citation_of_nonexistent_ac_is_asserted_unbacked(self):
        # FEAT-016 AC1: a claimed citation with nothing behind it is blocking.
        _, _, report = self.run_check("# @covers US-001-AC1\n# @covers US-009-AC9\n")
        unbacked = [f for f in ac_findings(report) if f["classification"] == "ASSERTED_UNBACKED"]
        self.assertEqual(len(unbacked), 1)
        self.assertEqual(unbacked[0]["severity"], "blocking")
        self.assertIn("US-009-AC9", unbacked[0]["detail"])
        self.assertEqual(report["dimensions"]["acceptance"]["dangling_citations"], ["US-009-AC9"])
        self.assertEqual(report["blocking_count"], 1)

    def test_uncited_ac_is_reported_as_no_citation_for_model_classification(self):
        # FEAT-010 AC10 input: the script reports the deterministic fact only.
        _, _, report = self.run_check("# @covers US-001-AC1\n")
        findings = ac_findings(report)
        self.assertEqual([f["classification"] for f in findings], ["NO_CITATION"])
        self.assertEqual(findings[0]["severity"], "advisory")
        self.assertIn("US-001-AC2", findings[0]["detail"])
        self.assertEqual(report["dimensions"]["acceptance"]["acs_uncited"], ["US-001-AC2"])
        self.assertNotIn("UNCITED_COVERAGE", {f["classification"] for f in report["findings"]})

    def test_fully_cited_existing_acs_yield_no_acceptance_findings(self):
        _, _, report = self.run_check("# @covers US-001-AC1\n# @covers US-001-AC2\n")
        self.assertEqual(ac_findings(report), [])
        self.assertEqual(report["dimensions"]["acceptance"]["acs_cited"],
                         ["US-001-AC1", "US-001-AC2"])

    def test_no_code_citations_leaves_every_ac_uncited_without_blocking(self):
        _, _, report = self.run_check(None)
        self.assertEqual({f["classification"] for f in ac_findings(report)}, {"NO_CITATION"})
        self.assertEqual(len(ac_findings(report)), 2)

    def test_strict_exit_code_follows_blocking_findings(self):
        docs, root, _ = self.run_check("# @covers US-009-AC9\n")
        argv = ["--docs-root", str(docs), "--code-root", str(root), "--strict"]
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(align.main(argv), 2)
        self.assertGreaterEqual(json.loads(out.getvalue())["blocking_count"], 1)
        (root / "tests" / "sample_test.py").write_text("# @covers US-001-AC1\n# @covers US-001-AC2\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(align.main(argv), 0)


if __name__ == "__main__":
    unittest.main()
