"""Outputs and inputs named by the project stay in its repository and out of git metadata."""
from pathlib import Path
from unittest.mock import patch

from documentor import cli, record, schemas, site

SECRET = "OUTSIDE-ONLY-TEXT"
HEADER = "<!-- helix:publish kind=how-to -->\n"
MODEL = f"""[system]
id = "shop"
name = "Shop"
[[element]]
id = "app"
name = "App"
kind = "container"
status = "built"
[[view]]
id = "guide"
type = "field-guide"
title = "Guide"
takeaway = "{SECRET}"
elements = ["app"]
"""


def write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return path


def project(root: Path, publish: str = "") -> Path:
    (root / ".git").mkdir(parents=True, exist_ok=True)
    write(root / "docs/helix/01-frame/prd.md", "# PRD\n")
    write(root / "docs/guide/developer/index.md", HEADER + "# Start\nhello\n")
    write(root / ".helix.yml", "flows:\n  - id: helix\n    root: docs/helix/\n"
                               "publish:\n  audiences: [developer]\n" + publish)
    return root


def build(root: Path, target: str) -> int:
    return site.main(["--root", str(root), "--target", target, "--no-build"])


def snapshot(directory: Path) -> dict:
    return {p.relative_to(directory).as_posix(): p.read_bytes() for p in directory.rglob("*") if p.is_file()}


def holding(directory: Path) -> list[Path]:
    return [p for p in directory.rglob("*") if p.is_file() and SECRET.encode() in p.read_bytes()]


# A: outputs

def test_mkdocs_with_a_linked_docs_dir_changes_nothing_outside(tmp_path):
    root = project(tmp_path / "repo", "  site:\n    content_dir: published\n")
    write(root / "mkdocs.yml", "site_name: x\n")
    write(tmp_path / "outside/published/keep.txt", "keep")
    (root / "docs-real").mkdir()
    (root / "docs").rename(root / "docs-real/docs")
    (root / "docs").symlink_to(tmp_path / "outside")
    write(root / ".helix.yml", "flows:\n  - id: helix\n    root: docs-real/docs/helix/\n"
          "publish:\n  out: docs-real/docs/guide\n  audiences: [developer]\n  site:\n    content_dir: published\n")
    before = snapshot(tmp_path / "outside")
    assert build(root, "mkdocs") == 1
    assert snapshot(tmp_path / "outside") == before


def test_static_with_a_linked_dot_helix_changes_nothing_outside(tmp_path):
    root = project(tmp_path / "repo")
    write(tmp_path / "outside/site/keep.txt", "keep")
    (root / ".helix").symlink_to(tmp_path / "outside")
    before = snapshot(tmp_path / "outside")
    assert build(root, "static") == 1
    assert snapshot(tmp_path / "outside") == before


def test_visuals_with_a_linked_folder_delete_nothing_outside(tmp_path):
    root = project(tmp_path / "repo", "  visuals: ux-builder\n")
    write(root / "docs/helix/02-design/architecture-model.toml", MODEL)
    for name in ("old.visual.json", "old.svg"):
        write(tmp_path / "outside" / name, "keep")
    (root / "docs/guide/visuals").symlink_to(tmp_path / "outside")
    before = snapshot(tmp_path / "outside")
    assert cli.main(["visuals", "--root", str(root), "--no-draw"]) == 1
    assert snapshot(tmp_path / "outside") == before


# B: in-place mkdocs

def test_in_place_mkdocs_refuses_an_asset_linked_outside(tmp_path):
    root = project(tmp_path / "repo")
    write(root / "mkdocs.yml", "site_name: x\n")
    write(tmp_path / "outside.pdf", SECRET)
    (root / "docs/guide/leak.pdf").symlink_to(tmp_path / "outside.pdf")
    assert build(root, "mkdocs") == 1


# C: architecture model

def test_static_refuses_an_architecture_model_linked_outside(tmp_path):
    root = project(tmp_path / "repo")
    write(tmp_path / "model.toml", MODEL)
    (root / "docs/helix/02-design").mkdir()
    (root / "docs/helix/02-design/architecture-model.toml").symlink_to(tmp_path / "model.toml")
    write(root / "docs/guide/architecture-views/guide.html", "<p>guide</p>")
    assert build(root, "static") == 1
    assert holding(root / ".helix") == []


# D: theme

def test_static_refuses_a_theme_stylesheet_linked_outside(tmp_path):
    root = project(tmp_path / "repo", "  theme: {name: brandy, tokens: tokens}\n")
    write(root / "tokens/manifest.json", '{"themes": [{"name": "brandy"}]}')
    write(tmp_path / "outside.css", f"/* {SECRET} */")
    (root / "tokens/themes").mkdir()
    (root / "tokens/themes/brandy.css").symlink_to(tmp_path / "outside.css")
    assert build(root, "static") == 1
    assert holding(root / ".helix") == []


# E and F: a HELIX root shared from elsewhere in the repository

def shared_root(tmp_path: Path) -> Path:
    top = tmp_path / "top"
    (top / ".git").mkdir(parents=True)
    sub = project(top / "sub", "  site:\n    repo_url: https://example.test/r\n")
    (sub / ".git").rmdir()
    (sub / "docs/helix").rename(top / "shared")
    (sub / "docs/helix").symlink_to(top / "shared")
    return sub


def test_record_links_from_a_shared_document_to_a_shared_file_use_the_repository_url(tmp_path):
    root = shared_root(tmp_path)
    write(root / "docs/helix/02-design/model.toml", "x = 1\n")
    write(root / "docs/helix/01-frame/prd.md", "# PRD\n[model](../02-design/model.toml)\n")
    assert record.main(["--root", str(root), "--dest", str(root / "out/record")]) == 0
    assert "(https://example.test/r/blob/main/shared/02-design/model.toml)" in (root / "out/record/prd.md").read_text()


def test_schemas_publish_a_reference_to_a_shared_file(tmp_path):
    root = shared_root(tmp_path)
    write(tmp_path / "top/common/customer.json", '{"type": "object"}\n')
    write(root / "docs/helix/01-frame/prd.md",
          "---\nddx:\n  schemas:\n    - {id: c, title: C, version: '1', path: ../common/customer.json,"
          " schemaFormat: json-schema}\n---\n# PRD\n")
    package = root / "browser"
    for name in ("index.js", "assets/index.html", "LICENSE-MIT", "LICENSE-APACHE",
                 "THIRD_PARTY_NOTICES.md", "provenance.json"):
        write(package / name, "fixture")
    with patch.object(schemas, "package", return_value=package):
        schemas.publish(root, {"flows": [{"id": "helix", "root": "docs/helix"}]},
                        root / "out/content", root / "out/static")
    assert list((root / "out/static/schemas/sources").glob("*.json"))


# git metadata

def test_record_gives_git_metadata_no_repository_url(tmp_path):
    root = project(tmp_path / "repo", "  site:\n    repo_url: https://example.test/r\n")
    write(root / ".git/HEAD", "ref: refs/heads/main\n")
    write(root / "docs/helix/01-frame/prd.md", "# PRD\n[head](../../../.git/HEAD)\n")
    assert record.main(["--root", str(root), "--dest", str(root / "out/record")]) == 0
    assert "example.test/r/blob/main/.git" not in (root / "out/record/prd.md").read_text()


def test_a_directory_a_gitdir_file_points_to_is_git_metadata(tmp_path):
    root = project(tmp_path / "repo")
    (root / ".git").rmdir()
    write(root / ".git", "gitdir: .store\n")
    write(root / ".store/private.md", HEADER + f"# Private\n{SECRET}\n")
    (root / "docs/guide/developer/leak.md").symlink_to(root / ".store/private.md")
    assert build(root, "static") == 1
    assert not (root / ".helix").exists()
