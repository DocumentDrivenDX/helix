"""authoring.export entries must stay inside the repository: unsafe ones are refused."""
from pathlib import Path
import tempfile
import unittest

from documentor import record as publisher


PAGE = "---\nddx:\n  authoring:\n    export:\n{entries}\n---\n# Deliverable\n"


class RecordExportContainmentTests(unittest.TestCase):
    def test_export_entries_outside_the_repo_are_refused_and_in_repo_ones_publish(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "repo"
            page = root / "docs/helix/02-design/design/deliverable.md"
            page.parent.mkdir(parents=True)
            outside = base / "outside-confidential.pdf"
            outside.write_bytes(b"%PDF-1.4 outside")
            dest = root / "published"
            opts = {"prefix": "record", "blob": "", "notes": dict(publisher.DEFAULT_NOTES),
                    "repo_root": root, "helix_rel": "docs/helix", "title": "Record"}

            def publish_with(entries: list[str]) -> int:
                page.write_text(PAGE.format(entries="".join(f"      - {e}\n" for e in entries)))
                return publisher.publish(root / "docs/helix", dest, "Example", opts)

            # A relative entry walking above the repo root is refused, not copied.
            with self.assertRaises(ValueError):
                publish_with(["../../../outside-confidential.pdf"])
            self.assertFalse((dest / "design/outside-confidential.pdf").exists())

            # An absolute entry is refused even though the join would swallow the repo root.
            with self.assertRaises(ValueError):
                publish_with([str(outside)])
            self.assertFalse((dest / "design/outside-confidential.pdf").exists())

            # A legitimate in-repo render still publishes beside the page.
            render = root / "docs/helix/02-design/design/deck.pdf"
            render.write_bytes(b"%PDF-1.4 in-repo")
            self.assertEqual(publish_with(["docs/helix/02-design/design/deck.pdf"]), 0)
            self.assertEqual((dest / "design/deck.pdf").read_bytes(), b"%PDF-1.4 in-repo")
            self.assertIn("[PDF](/record/design/deck.pdf)", (dest / "design/deliverable.md").read_text())

    def test_in_repo_symlink_export_keeps_its_entry_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "repo"
            page = root / "docs/helix/02-design/design/deliverable.md"
            page.parent.mkdir(parents=True)
            blob = root / "docs/helix/02-design/design/blob123"
            blob.write_bytes(b"%PDF-1.4 via-symlink")
            (page.parent / "deck.pdf").symlink_to(blob.name)
            dest = root / "published"
            opts = {"prefix": "record", "blob": "", "notes": dict(publisher.DEFAULT_NOTES),
                    "repo_root": root, "helix_rel": "docs/helix", "title": "Record"}
            page.write_text(PAGE.format(entries="      - docs/helix/02-design/design/deck.pdf\n"))
            self.assertEqual(publisher.publish(root / "docs/helix", dest, "Example", opts), 0)
            self.assertEqual((dest / "design/deck.pdf").read_bytes(), b"%PDF-1.4 via-symlink")
            self.assertIn("[PDF](/record/design/deck.pdf)", (dest / "design/deliverable.md").read_text())


if __name__ == "__main__":
    unittest.main()