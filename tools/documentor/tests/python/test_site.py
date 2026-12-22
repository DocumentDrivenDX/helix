"""The site's Linker: a page's relative links become site URLs, repository URLs, or copied assets."""
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from documentor import site
from documentor.lib import config_of
from documentor.site import Linker


class LinkerTests(unittest.TestCase):
    def test_image_inside_a_link_rewrites_both_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            page = root / "docs/guide/developer/architecture.md"
            svg = root / "docs/guide/views/deployment.svg"
            svg.parent.mkdir(parents=True)
            page.parent.mkdir(parents=True)
            svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
            content = root / "content/guide"
            linker = Linker(root, content, {}, "", "main", "/guide")
            body = linker.rewrite(page, "[![Where it runs](../views/deployment.svg)](../views/deployment.svg)\n")
            url = "/guide/files/docs/guide/views/deployment.svg"
            self.assertEqual(body, f"[![Where it runs]({url})]({url})\n")
            self.assertTrue((content / "files/docs/guide/views/deployment.svg").is_file())


class LinkSectionsTests(unittest.TestCase):
    def test_a_generated_section_joins_a_scaffolded_sites_navigation_before_the_report(self):
        import yaml

        from documentor.site import link_sections

        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "content" / "estate").mkdir(parents=True)
            (site / "hugo.yaml").write_text(yaml.safe_dump({"params": {"sections": [
                {"id": "developer", "url": "/developer/"}]}}))
            config = {"publish": {"site": {"sections": [
                {"id": "estate", "title": "The estate", "generated": {"command": "true"}},
                {"id": "absent", "title": "Absent", "generated": {"command": "true"}}]}}}
            link_sections(config, site)
            ids = [s["id"] for s in yaml.safe_load((site / "hugo.yaml").read_text())["params"]["sections"]]
            self.assertEqual(ids, ["developer", "estate"], "a section that wrote nothing is not linked")

if __name__ == "__main__":
    unittest.main()


class StaticSiteOutsideTheCheckoutTests(unittest.TestCase):
    def test_a_static_site_outside_the_repository_still_publishes_its_record(self):
        from documentor.site import main as site_main

        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            root = tmp / "repo"
            (root / "docs/helix/01-frame").mkdir(parents=True)
            (root / "docs/helix/01-frame/prd.md").write_text("---\nddx:\n  id: PRD-1\n---\n# PRD\n")
            (root / ".helix.yml").write_text(
                "flows:\n  - id: helix\n    root: docs/helix/\n"
                "publish:\n  site:\n    title: Example\n    record: true\n")
            outside = tmp / "site-out"
            self.assertEqual(site_main(["--root", str(root), "--target", "static",
                                        "--site", str(outside), "--no-build"]), 0)
            self.assertTrue((outside / "content" / "record" / "_index.md").is_file())
            self.assertIn("# PRD", (outside / "content" / "record" / "prd.md").read_text())
            self.assertTrue((root / "docs/helix/01-frame/prd.md").is_file(), "the sources stay put")


# --- what a site may publish: only what lies in the git repository, outside .git ---------------------

SECRET = "OUTSIDE-ONLY-TEXT"
HEADER = "<!-- helix:publish kind=how-to -->\n"


def git_project(tmp: Path, extra: str = "") -> Path:
    root = tmp / "repo"
    (root / ".git").mkdir(parents=True)
    (root / "docs/helix/01-frame").mkdir(parents=True)
    (root / "docs/helix/01-frame/prd.md").write_text("# PRD\n")
    (root / "docs/guide/developer").mkdir(parents=True)
    (root / "docs/guide/developer/index.md").write_text(HEADER + "# Start\nhello\n")
    (root / ".helix.yml").write_text("flows:\n  - id: helix\n    root: docs/helix/\n"
                                     "publish:\n  audiences: [developer]\n" + extra)
    return root


def files_holding(directory: Path, text: str = SECRET) -> list[Path]:
    return [p for p in directory.rglob("*") if p.is_file() and not p.is_symlink() and text.encode() in p.read_bytes()]


# mkdocs copies pages only when the guide is not already where mkdocs reads it.
MKDOCS = "  site:\n    content_dir: published\n"


def link_outside(tmp: Path, root: Path, what: str) -> None:
    outside = tmp / "outside"
    (outside / "developer").mkdir(parents=True)
    (outside / "developer/leak.md").write_text(HEADER + f"# Leak\n{SECRET}\n")
    if what == "page":
        (root / "docs/guide/developer/leak.md").symlink_to(outside / "developer/leak.md")
        return
    link = root / ("docs/guide/developer" if what == "audience folder" else "docs/guide")
    shutil.rmtree(link)
    link.symlink_to(outside / "developer" if what == "audience folder" else outside)


class SiteContainmentTests(unittest.TestCase):
    def test_every_target_refuses_outside_pages_before_writing_them(self):
        for target in ("mkdocs", "static", "hextra", "hugo"):
            for what in ("page", "audience folder", "publish.out"):
                with self.subTest(target=target, what=what), tempfile.TemporaryDirectory() as tmp:
                    tmp = Path(tmp).resolve()
                    root = git_project(tmp, MKDOCS if target == "mkdocs" else "")
                    if target == "mkdocs":
                        (root / "mkdocs.yml").write_text("site_name: x\n")
                    if target == "hugo":
                        (root / "hugo.yaml").write_text("title: x\n")
                    link_outside(tmp, root, what)
                    status = site.main(["--root", str(root), "--target", target, "--no-build"])
                    self.assertEqual(status, 1)
                    self.assertEqual(files_holding(root), [], "nothing outside was copied in")

    def test_links_into_git_metadata_are_refused(self):
        for target in ("mkdocs", "static"):
            for what in ("page", "asset"):
                with self.subTest(target=target, what=what), tempfile.TemporaryDirectory() as tmp:
                    tmp = Path(tmp).resolve()
                    root = git_project(tmp, MKDOCS if target == "mkdocs" else "")
                    if target == "mkdocs":
                        (root / "mkdocs.yml").write_text("site_name: x\n")
                    (root / ".git/private.html").write_text(HEADER + f"# x\n{SECRET}\n")
                    if what == "page":
                        (root / "docs/guide/developer/leak.md").symlink_to(root / ".git/private.html")
                    else:
                        (root / "docs/guide/developer/index.md").write_text(
                            HEADER + "# Start\n[see](../../../.git/private.html)\n")
                    self.assertEqual(site.main(["--root", str(root), "--target", target, "--no-build"]), 1)
                    published = root / (".helix/site" if target == "static" else "docs/published")
                    self.assertEqual(files_holding(published), [])

    def test_a_field_guide_linking_outside_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            root = git_project(tmp)
            (root / "docs/helix/02-design").mkdir()
            (root / "docs/helix/02-design/architecture-model.toml").write_text(
                '[[view]]\nid = "guide"\ntype = "field-guide"\ndocument = "guide.html"\nelements = []\n')
            (tmp / "secret.html").write_text(SECRET)
            (root / "docs/guide/architecture-views").mkdir()
            (root / "docs/guide/architecture-views/guide.html").symlink_to(tmp / "secret.html")
            out = tmp / "site"
            with self.assertRaises(ValueError):
                site.presentations(root, config_of(root), out, 1, hextra=False)
            self.assertEqual(files_holding(out) if out.exists() else [], [])

    def test_visuals_linking_outside_are_not_embedded(self):
        for name in ("shop.svg", "shop.visual.json"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                tmp = Path(tmp).resolve()
                root = git_project(tmp, "  visuals: ux-builder\n")
                drawn = root / "docs/guide/visuals"
                drawn.mkdir()
                document = {"extensions": {"umf.visual": {"id": "shop", "title": SECRET, "nodes": []}}}
                (drawn / "shop.visual.json").write_text(json.dumps(document))
                (drawn / "shop.svg").write_text(f"<svg>{SECRET}</svg>")
                (drawn / name).rename(tmp / name)
                (drawn / name).symlink_to(tmp / name)
                with self.assertRaises(ValueError):
                    site.show_visuals(root, config_of(root), "```visual id=shop\n```\n")

    def test_a_subproject_may_share_a_helix_root_from_its_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp).resolve()
            (tmp / "repo/.git").mkdir(parents=True)
            shared = tmp / "repo/shared/helix"
            (shared / "01-frame").mkdir(parents=True)
            (shared / "01-frame/prd.md").write_text("# PRD\n")
            (shared / "diagram.svg").write_text("<svg/>")
            root = git_project(tmp / "unused").rename(tmp / "repo/sub")
            shutil.rmtree(root / ".git")
            shutil.rmtree(root / "docs/helix")
            (root / "docs/helix").symlink_to(shared)
            (root / "docs/guide/developer/index.md").write_text(
                HEADER + "# Start\n[PRD](../../helix/01-frame/prd.md) ![d](../../helix/diagram.svg)\n")
            (root / ".helix.yml").write_text(
                "flows:\n  - id: helix\n    root: docs/helix/\npublish:\n  audiences: [developer]\n"
                "  site:\n    record: true\n    repo_url: https://example.test/r\n")
            self.assertEqual(site.main(["--root", str(root), "--target", "static", "--no-build"]), 0)
            content = root / ".helix/site/content"
            self.assertIn("# PRD", (content / "record/prd.md").read_text())
            page = (content / "developer/_index.md").read_text()
            self.assertIn("https://example.test/r/blob/main/shared/helix/01-frame/prd.md", page)
            self.assertIn("/files/_repository/shared/helix/diagram.svg", page)
            self.assertTrue((root / ".helix/site/static/files/_repository/shared/helix/diagram.svg").is_file())


class CheckSiteCloneFallbackTests(unittest.TestCase):
    def test_a_partial_clone_left_by_a_failed_hard_link_copy_is_replaced(self):
        from unittest import mock

        real_run = site.subprocess.run

        def failing_cp(cmd, *args, **kwargs):
            if cmd[:2] == ["cp", "-al"]:
                Path(cmd[-1]).mkdir()
                return site.subprocess.CompletedProcess(cmd, 1, b"", b"")
            return real_run(cmd, *args, **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "docs").mkdir()
            (root / "docs/a.md").write_text("a\n")
            with mock.patch.object(site, "content_root_for", return_value=root / "content"), \
                    mock.patch.object(site, "config_of", return_value={}), \
                    mock.patch.object(site.subprocess, "run", side_effect=failing_cp), \
                    mock.patch.object(site, "build", return_value=0) as build:
                status = site.check_site(root, root / "site", False, None)
            self.assertEqual(status, 0)
            self.assertTrue(build.called)
