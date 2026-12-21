"""Project data cannot name its way out of the repository: view ids, evidence checkouts, docs_dir."""
import dataclasses

import pytest

from documentor import site
from documentor.architecture import model as am
from documentor.architecture import tour

MODEL = """[system]
id = "shop"
name = "Shop"
[[element]]
id = "app"
name = "App"
kind = "system"
status = "built"
tier = 1
zone = "Apps"
evidence = [{ path = "app.py", contains = "def main" }]
[[view]]
id = "deployment"
type = "deployment"
present = true
elements = ["app"]
"""


def project(root, model=MODEL):
    for path, text in {
        "docs/helix/01-frame/prd.md": "# PRD\n",
        "docs/helix/02-design/architecture-model.toml": model,
        "docs/guide/developer/index.md": "<!-- helix:publish kind=how-to -->\n# Start\nhello\n",
        "app.py": "def main():\n    pass\n",
        ".helix.yml": "flows:\n  - id: helix\n    root: docs/helix/\npublish:\n  audiences: [developer]\n",
    }.items():
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text(text)
    (root / ".git").mkdir()
    return root


@pytest.mark.parametrize("bad", ["../escape", "a/b", "a\\\\b", "..", ".hidden", "", "/tmp/x"])
def test_a_view_id_that_is_not_a_plain_name_fails_the_build(tmp_path, capsys, monkeypatch, bad):
    root = project(tmp_path / "repo", MODEL.replace('id = "deployment"', f'id = "{bad}"'))
    monkeypatch.setattr(tour, "render", lambda out: 3)
    assert site.main(["--root", str(root), "--target", "static", "--no-build"]) == 1
    assert "plain name" in capsys.readouterr().err


def test_a_presentation_output_path_is_never_an_operator_grant(tmp_path, monkeypatch):
    """Even if a bad id got past the model, the path the site composes from it grants nothing."""
    root = project(tmp_path / "repo")
    escaped = tmp_path / "escaped"
    load = am.load

    def bad_id(*args, **kwargs):
        model = load(*args, **kwargs)
        view = dataclasses.replace(model.views["deployment"], id=str(escaped))
        return dataclasses.replace(model, views={view.id: view})

    monkeypatch.setattr(am, "load", bad_id)
    monkeypatch.setattr(tour, "render", lambda out: 3)
    assert site.main(["--root", str(root), "--target", "static", "--no-build"]) == 1
    assert not escaped.exists()


def test_an_evidence_checkout_linked_out_of_the_project_is_refused(tmp_path):
    root = project(tmp_path / "repo", MODEL.replace('path = "app.py"', 'repo = "lib", path = "app.py"')
                   + '[repos]\nlib = "vendor"\n')
    (tmp_path / "outside").mkdir()
    (tmp_path / "outside/app.py").write_text("def main():\n    pass\n")
    (root / "vendor").symlink_to(tmp_path / "outside")
    model = am.load(am.default_model(root), root)
    assert any("outside the repository" in p for p in am.model_problems(model, root))


@pytest.mark.parametrize("kind", ["directory", "file"])
def test_mkdocs_refuses_git_metadata_in_the_docs_dir(tmp_path, capsys, kind):
    root = project(tmp_path / "repo")
    (root / "mkdocs.yml").write_text("site_name: x\n")
    entry = root / "docs/vendored/.git"
    entry.parent.mkdir()
    if kind == "directory":
        entry.mkdir()
        (entry / "config").write_text("x")
    else:
        entry.write_text("x\n")
    assert site.main(["--root", str(root), "--target", "mkdocs", "--no-build"]) == 1
    assert ".git" in capsys.readouterr().err
