"""The record's destination is wiped and rebuilt before it is written: it must stay confined to
the repository. `--dest` may not be the repo root or an ancestor of it nor anywhere outside the
checkout, and `publish.site.record_dir` may not walk up out of the site content root."""
from pathlib import Path
import tempfile
import unittest

from documentor import record


def make_repo(tmp: Path) -> Path:
    """A minimal fake HELIX checkout with files that must survive a refused run."""
    root = tmp / "repo"
    (root / "docs/helix/01-frame").mkdir(parents=True)
    (root / "docs/helix/01-frame/prd.md").write_text("# PRD\n")
    (root / ".helix.yml").write_text(
        "flows:\n  - id: helix\n    root: docs/helix/\n"
        "publish:\n  site:\n    title: Example\n")
    (root / "SENTINEL.md").write_text("# Do not delete\n")
    (root / "keepdir").mkdir()
    return root


class RecordConfinementTests(unittest.TestCase):
    def test_record_refuses_unsafe_destinations_and_record_dirs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            # --dest at the repo root: refused with exit 1; the checkout stays intact.
            root = make_repo(tmp)
            self.assertEqual(record.main(["--root", str(root), "--dest", str(root)]), 1)
            self.assertTrue((root / "SENTINEL.md").is_file())
            self.assertTrue((root / ".helix.yml").is_file())
            self.assertFalse((root / "_index.md").exists())

            # record_dir "..": refused before anything is published; the content root's parent,
            # with its precious file, survives.
            root = make_repo(tmp / "second")
            (root / ".helix.yml").write_text(
                "flows:\n  - id: helix\n    root: docs/helix/\n"
                "publish:\n  site:\n    title: Example\n    content_root: site/content\n"
                "    record_dir: '..'\n")
            (root / "site").mkdir()
            (root / "site" / "PRECIOUS.txt").write_text("keep me\n")
            config = {"flows": [{"id": "helix", "root": "docs/helix/"}],
                      "publish": {"site": {"title": "Example", "content_root": "site/content",
                                           "record_dir": ".."}}}
            with self.assertRaises(ValueError):
                record.options(root, config)
            self.assertEqual(record.main(["--root", str(root)]), 1)
            self.assertTrue((root / "site" / "PRECIOUS.txt").is_file())

            # record_dir "/" empties after stripping: refused rather than aimed at the content root.
            root = make_repo(tmp / "empty")
            config = {"flows": [{"id": "helix", "root": "docs/helix/"}],
                      "publish": {"site": {"title": "Example", "record_dir": "/"}}}
            with self.assertRaises(ValueError):
                record.options(root, config)

            # An absolute --dest outside the repository (and thus outside the content root):
            # refused; nothing is created there.
            root = make_repo(tmp / "third")
            outside = tmp / "outside-site"
            self.assertEqual(record.main(["--root", str(root), "--dest", str(outside)]), 1)
            self.assertFalse(outside.exists())

            # A legitimate destination inside the repository still publishes.
            root = make_repo(tmp / "fourth")
            dest = root / "out" / "record"
            self.assertEqual(record.main(["--root", str(root), "--dest", str(dest)]), 0)
            self.assertTrue((dest / "_index.md").is_file())

    def test_record_refuses_destinations_at_the_helix_root_around_it_or_in_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            # --dest at or above the HELIX source root: refused; the governed sources survive.
            root = make_repo(tmp / "one")
            self.assertEqual(record.main(["--root", str(root), "--dest", str(root / "docs")]), 1)
            self.assertTrue((root / "docs/helix/01-frame/prd.md").is_file())
            self.assertFalse((root / "docs/_index.md").exists())

            # A content_root of "." with record_dir docs aims the same directory: refused.
            root = make_repo(tmp / "two")
            (root / ".helix.yml").write_text(
                "flows:\n  - id: helix\n    root: docs/helix/\n"
                "publish:\n  site:\n    title: Example\n    content_root: '.'\n"
                "    record_dir: docs\n")
            self.assertEqual(record.main(["--root", str(root)]), 1)
            self.assertTrue((root / "docs/helix/01-frame/prd.md").is_file())
            self.assertFalse((root / "docs/_index.md").exists())

            # --dest inside the repository's .git: refused; git metadata survives.
            root = make_repo(tmp / "three")
            (root / ".git").mkdir()
            (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
            self.assertEqual(record.main(["--root", str(root), "--dest", str(root / ".git")]), 1)
            self.assertEqual((root / ".git" / "HEAD").read_text(), "ref: refs/heads/main\n")

            # A destination inside the repository but away from the sources and git still publishes.
            root = make_repo(tmp / "four")
            dest = root / "docs" / "website" / "content" / "record"
            self.assertEqual(record.main(["--root", str(root), "--dest", str(dest)]), 0)
            self.assertTrue((dest / "_index.md").is_file())

    def test_record_refuses_every_flow_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp))
            (root / ".helix.yml").write_text(
                "flows:\n  - id: helix\n    root: docs/helix/\n  - id: atlas\n    root: knowledge/\n")
            (root / "knowledge").mkdir()
            (root / "knowledge" / "atlas.md").write_text("# Atlas\n")
            for dest in ("knowledge", "knowledge/record"):
                self.assertEqual(record.main(["--root", str(root), "--dest", str(root / dest)]), 1, dest)
            self.assertEqual((root / "knowledge" / "atlas.md").read_text(), "# Atlas\n")

    def test_record_refuses_protected_paths_under_another_spelling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp))
            if not (root / "DOCS").is_dir():
                self.skipTest("case-sensitive filesystem: another spelling is another directory")
            (root / ".git").mkdir()
            (root / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
            for dest in ("Docs", "docs/HELIX", "docs/HELIX/record", ".GIT"):
                self.assertEqual(record.main(["--root", str(root), "--dest", str(root / dest)]), 1, dest)
            self.assertTrue((root / "docs/helix/01-frame/prd.md").is_file())
            self.assertTrue((root / ".git" / "HEAD").is_file())

    def test_record_accepts_the_repository_under_another_spelling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(Path(tmp))
            other = root.parent / "REPO"
            if not other.is_dir():
                self.skipTest("case-sensitive filesystem: another spelling is another directory")
            self.assertEqual(record.main(["--root", str(root), "--dest", str(other / "out" / "record")]), 0)
            self.assertTrue((root / "out" / "record" / "_index.md").is_file())
            for dest in (other, other / "docs", other / "docs/helix/record"):
                self.assertEqual(record.main(["--root", str(root), "--dest", str(dest)]), 1, dest)
            self.assertTrue((root / "docs/helix/01-frame/prd.md").is_file())
            self.assertTrue((root / "SENTINEL.md").is_file())
    def test_record_refuses_symlinked_artifacts_that_escape_the_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            # A .md symlink under the HELIX root whose target lies outside the repository:
            # refused; no page is published and nothing leaks into the record section.
            root = make_repo(tmp / "repo")
            secret = tmp / "secret.md"
            secret.write_text("# Private\noutside content\n")
            (root / "docs/helix/01-frame/leak.md").symlink_to(secret)
            dest = root / "out" / "record"
            self.assertEqual(record.main(["--root", str(root), "--dest", str(dest)]), 1)
            self.assertFalse((dest / "leak.md").exists())
            self.assertTrue((root / "SENTINEL.md").is_file())

            # An absolute-path symlink leaving the repository is refused the same way.
            root = make_repo(tmp / "absolute")
            (root / "docs/helix/02-design").mkdir()
            (root / "docs/helix/02-design/drift.md").symlink_to(Path(tmp) / "elsewhere" / "doc.md")
            self.assertEqual(record.main(["--root", str(root), "--dest", str(root / "out" / "record")]), 1)
            self.assertFalse((root / "out" / "record" / "drift.md").exists())

            # Legitimate behaviour stays: an in-repo symlink still publishes its target,
            # and a plain file next to one is unaffected.
            root = make_repo(tmp / "in-repo")
            real = root / "docs" / "helix" / "01-frame" / "real.md"
            real.write_text("# Real\n")
            (root / "docs/helix/01-frame/alias.md").symlink_to(real)
            self.assertEqual(record.main(["--root", str(root), "--dest", str(root / "out" / "record")]), 0)
            self.assertIn("Real", (root / "out" / "record" / "alias.md").read_text())
            self.assertTrue((root / "out" / "record" / "prd.md").is_file())

    def test_record_refuses_symlinked_folders_that_escape_the_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)

            # An activity folder that is a symlink whose target lies outside the repository:
            # its Markdown files are refused too, not just final-component links.
            root = make_repo(tmp / "folder")
            outside = tmp / "outside-design"
            outside.mkdir()
            (outside / "drift.md").write_text("# Drift\nprivate design\n")
            (root / "docs/helix/02-design").symlink_to(outside)
            dest = root / "out" / "record"
            self.assertEqual(record.main(["--root", str(root), "--dest", str(dest)]), 1)
            self.assertFalse((dest / "drift.md").exists())
            self.assertTrue((root / "SENTINEL.md").is_file())

            # The flow root itself as a symlink leaving the repository: everything under it
            # resolves outside and is refused; the checkout stays intact.
            root = make_repo(tmp / "helix-root")
            real = tmp / "real-helix"
            real.mkdir()
            (real / "01-frame").mkdir()
            (root / "docs/helix/01-frame/prd.md").rename(real / "01-frame" / "prd.md")
            (root / "docs/helix/01-frame").rmdir()
            (root / "docs/helix").rmdir()
            (root / "docs/helix").symlink_to(real)
            self.assertEqual(record.main(["--root", str(root), "--dest", str(root / "out" / "record")]), 1)
            self.assertFalse((root / "out" / "record" / "prd.md").exists())
            self.assertTrue((root / "SENTINEL.md").is_file())

    def test_record_refuses_links_into_git_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for what in ("artifact", "image", "export"):
                root = make_repo(tmp / what)
                (root / ".git").mkdir()
                (root / ".git/private.md").write_text("# Private\n")
                frame = root / "docs/helix/01-frame"
                if what == "artifact":
                    (frame / "leak.md").symlink_to(root / ".git/private.md")
                elif what == "image":
                    (frame / ".git").mkdir()
                    (frame / ".git/private.svg").write_text("<svg/>")
                    (frame / "prd.md").write_text("# PRD\n![x](.git/private.svg)\n")
                else:
                    (frame / "prd.md").write_text("---\nddx:\n  authoring:\n    export:\n      - .git/private.md\n---\n# PRD\n")
                dest = root / "out" / "record"
                self.assertEqual(record.main(["--root", str(root), "--dest", str(dest)]), 1, what)
                self.assertEqual([p.name for p in dest.rglob("*") if p.name.startswith(("leak", "private"))], [], what)

    def test_record_publishes_a_helix_root_shared_from_the_same_git_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            sub = make_repo(tmp)  # tmp/repo plays the subproject
            top = tmp / "top"
            (top / ".git").mkdir(parents=True)
            sub = sub.rename(top / "sub")
            (sub / "docs/helix").rename(top / "shared")
            (sub / "docs/helix").symlink_to(top / "shared")
            self.assertEqual(record.main(["--root", str(sub), "--dest", str(sub / "out" / "record")]), 0)
            self.assertIn("# PRD", (sub / "out/record/prd.md").read_text())


if __name__ == "__main__":
    unittest.main()
