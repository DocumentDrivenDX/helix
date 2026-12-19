"""The generated architecture views and the checks that keep them true (HELIX's architecture views)."""

import json
import re
from pathlib import Path

import pytest

from documentor import visuals
from documentor.architecture import estate
from documentor.cli import main
from documentor.architecture.model import (
    DEFAULT_THEME,
    MAX_VIEW_ELEMENTS,
    Element,
    Evidence,
    Group,
    Model,
    Relation,
    System,
    View,
    default_owner,
    fact_problems,
    load,
    model_problems,
)
from documentor.architecture.views import plate_problems, render, replace_views, run



def _evidence(path: str = "app.py", contains: str = "APP") -> tuple[Evidence, ...]:
    return (Evidence(path, contains),)


def _element(element_id: str, **fields: object) -> Element:
    values: dict = {"name": element_id.title(), "kind": "container", "status": "built"}
    values |= fields
    values.setdefault("owner", default_owner(values["kind"], "atlas"))
    return Element(id=element_id, evidence=_evidence(), **values)


ATLAS = System(id="atlas", name="atlas", regenerate="just architecture")


def _model(*elements: Element, relations: tuple[Relation, ...] = (), views=()) -> Model:
    theme = dict(DEFAULT_THEME)
    return Model({e.id: e for e in elements}, relations, {v.id: v for v in views}, (), ATLAS, theme)


def _root(tmp_path: Path) -> Path:
    (tmp_path / "app.py").write_text("APP = 1\n")
    return tmp_path




def test_evidence_that_no_longer_holds_is_reported(tmp_path: Path) -> None:
    root = _root(tmp_path)
    gone = Element("db", "Db", "store", "built", (Evidence("missing.py", "x"),))
    moved = Element("api", "Api", "container", "built", (Evidence("app.py", "ROUTER"),))
    bare = Element("ui", "Ui", "container", "built", ())
    problems = model_problems(_model(gone, moved, bare), root)
    assert problems == [
        "element db: evidence file missing.py does not exist",
        "element api: app.py no longer contains 'ROUTER'",
        "element ui: no evidence",
    ]


@pytest.fixture
def cross_repo_model(tmp_path: Path) -> tuple[Path, Path, Path]:
    root, peer = tmp_path / "project", tmp_path / "peer"
    root.mkdir()
    peer.mkdir()
    (root / "app.py").write_text("LOCAL_SERVICE = 1\n")
    (peer / "app.py").write_text("PEER_SERVICE = 1\n")
    (root / ".helix.yml").write_text(
        "flows: [{id: helix, root: docs/helix}]\n"
        "publish:\n"
        "  audiences: [developer]\n"
        "  views: artifact\n"
        "  skip: [developer/index, developer/architecture, developer/walkthrough, developer/developer-guide]\n"
    )
    source = root / "docs/helix/02-design/architecture-model.toml"
    source.parent.mkdir(parents=True)
    source.write_text(
        '''
[system]
id = "shop"

[repos]
shop = "../old-checkout"
payments = "../peer"

[[element]]
id = "shop"
name = "Shop"
kind = "system"
status = "built"
evidence = [{ repo = "shop", path = "app.py", contains = "LOCAL_SERVICE" }]

[[element]]
id = "billing"
name = "Billing"
kind = "container"
status = "built"
owner = "payments"
system = "payments"
evidence = [{ repo = "payments", path = "app.py", contains = "PEER_SERVICE" }]

[[relation]]
from = "shop"
to = "billing"
label = "pays"
status = "built"
evidence = [
    { path = "app.py", contains = "LOCAL_SERVICE" },
    { repo = "payments", path = "app.py", contains = "PEER_SERVICE" },
]
''',
        encoding="utf-8",
    )
    return root, peer, source


def test_both_checks_accept_local_and_peer_evidence(
    cross_repo_model: tuple[Path, Path, Path],
) -> None:
    root, peer, source = cross_repo_model
    assert main(["views", "--check", "--root", str(root)]) == 0
    assert main(["check", "--root", str(root)]) == 0
    model = load(source)
    assert model.elements["billing"].system == "payments"
    diagram = render(model, View("map", "LR", ("shop", "billing")))
    assert "class billing platform" in diagram
    assert "class shop shop" in diagram
    assert "class billing payments" not in diagram
    source.write_text(source.read_text().replace('"../peer"', json.dumps(str(peer))))
    assert model_problems(load(source), root) == []


@pytest.mark.parametrize(
    ("checkout", "expected"),
    [
        ("project", "relation shop -> billing: app.py no longer contains 'LOCAL_SERVICE'"),
        ("peer", "relation shop -> billing: payments:app.py no longer contains 'PEER_SERVICE'"),
    ],
)
def test_mixed_evidence_checks_each_checkout(
    cross_repo_model: tuple[Path, Path, Path], checkout: str, expected: str
) -> None:
    root, peer, source = cross_repo_model
    folder = root if checkout == "project" else peer
    (folder / "app.py").write_text("UNRELATED = 1\n")
    assert expected in model_problems(load(source), root)


def test_missing_file_is_distinct_from_unavailable_checkout(
    cross_repo_model: tuple[Path, Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    root, peer, _ = cross_repo_model
    (peer / "app.py").unlink()
    with pytest.raises(SystemExit) as missing:
        main(["views", "--check", "--root", str(root)])
    assert missing.value.code == 1
    assert "evidence file payments:app.py does not exist" in capsys.readouterr().out

    peer.rmdir()
    expected = "evidence payments:app.py is unverifiable (repo 'payments' not available)"
    with pytest.raises(SystemExit) as unavailable:
        main(["views", "--check", "--root", str(root)])
    assert unavailable.value.code == 1
    assert expected in capsys.readouterr().out
    assert main(["check", "--root", str(root)]) == 1
    assert expected in capsys.readouterr().out


def test_unknown_owner_and_evidence_repo_are_rejected(
    cross_repo_model: tuple[Path, Path, Path],
) -> None:
    root, _, source = cross_repo_model
    source.write_text(source.read_text().replace('payments = "../peer"\n', ""))
    problems = model_problems(load(source), root)
    assert "element billing: unknown owner payments" in problems
    assert "element billing: unknown evidence repo 'payments' for app.py" in problems


def test_qualified_evidence_stays_inside_its_checkout(
    cross_repo_model: tuple[Path, Path, Path],
) -> None:
    root, peer, source = cross_repo_model
    (peer / "app.py").unlink()
    (peer / "app.py").symlink_to(root / "app.py")
    assert "element billing: evidence path payments:app.py must stay inside its checkout" in (
        model_problems(load(source), root)
    )


def test_estate_and_visuals_keep_the_evidence_repository(
    cross_repo_model: tuple[Path, Path, Path],
) -> None:
    # app.py exists in both checkouts; each citation must keep naming its own repository.
    root, _, source = cross_repo_model
    peer_model = (
        '[system]\nid = "payments"\n'
        '[[element]]\nid = "payments"\nname = "Payments"\nkind = "system"\nstatus = "built"\n'
        '[[element]]\nid = "shop"\nname = "Shop"\nkind = "system"\nstatus = "built"\nsystem = "shop"\n'
        '[[relation]]\nfrom = "shop"\nto = "payments"\nlabel = "is paid by"\nstatus = "built"\n'
        'evidence = [{ path = "pay.py", contains = "PEER_SERVICE" }]\n'
    )
    findings = estate.Findings()
    systems = {
        "shop": estate.load_system({"id": "shop", "repo": "shop"}, source.read_text(), "a", findings),
        "payments": estate.load_system({"id": "payments", "repo": "payments"}, peer_model, "b", findings),
    }
    pairs = estate.check_claims(systems, findings)
    assert findings.blocking == 0
    page = estate.render({}, systems, pairs, findings)
    assert "| shop | payments | pays | is paid by | `shop: app.py`, `payments: app.py`, `payments: pay.py` |" in page

    projection = visuals.Projection(root, source)
    assert projection.node("billing")["evidence"] == [
        {"repo": "payments", "path": "app.py", "contains": "PEER_SERVICE"}
    ]
    assert projection.edges(["shop", "billing"])[0]["evidence"] == [
        {"path": "app.py", "contains": "LOCAL_SERVICE"},
        {"repo": "payments", "path": "app.py", "contains": "PEER_SERVICE"},
    ]


@pytest.fixture
def planned_model(tmp_path: Path) -> Path:
    _root(tmp_path)
    (tmp_path / ".helix.yml").write_text(
        "flows: [{id: helix, root: docs/helix}]\n"
        "publish:\n"
        "  audiences: [developer]\n"
        "  views: artifact\n"
        "  skip: [developer/index, developer/architecture, developer/walkthrough, developer/developer-guide]\n"
    )
    path = tmp_path / "docs/helix/02-design/architecture-model.toml"
    path.parent.mkdir(parents=True)
    path.write_text(
        """
[[element]]
id = "api"
name = "API"
kind = "container"
status = "built"
evidence = [{ path = "app.py", contains = "APP = 1" }]

[[element]]
id = "index"
name = "Search index"
kind = "store"
status = "decided"
source = { kind = "plan", ref = "Search rollout, step 2" }

[[relation]]
from = "api"
to = "index"
label = "queries"
status = "unknown"
source = { kind = "plan", ref = "Search rollout, open question" }
""",
        encoding="utf-8",
    )
    return path


@pytest.mark.parametrize("command", [("views", "--check"), ("check",)])
def test_checks_show_plan_sources_as_unverified(
    planned_model: Path, capsys: pytest.CaptureFixture[str], command: tuple[str, ...]
) -> None:
    assert main([*command, "--root", str(planned_model.parents[3])]) == 0
    output = capsys.readouterr().out
    assert "element index: unverified plan reference 'Search rollout, step 2'" in output
    assert "relation api -> index: unverified plan reference 'Search rollout, open question'" in output


@pytest.mark.parametrize("status", ["built", "placeholder"])
def test_plan_source_cannot_replace_required_file_evidence(
    planned_model: Path, status: str
) -> None:
    planned_model.write_text(planned_model.read_text().replace('"decided"', f'"{status}"'))
    assert "element index: no evidence" in model_problems(
        load(planned_model), planned_model.parents[3]
    )


@pytest.mark.parametrize(
    "source",
    ['"rollout"', '{ kind = "plan", ref = " " }', '{ kind = "plan", ref = 2 }',
     '{ kind = "other", ref = "step" }'],
)
def test_malformed_plan_sources_fail(planned_model: Path, source: str) -> None:
    planned_model.write_text(
        planned_model.read_text().replace('{ kind = "plan", ref = "Search rollout, step 2" }', source)
    )
    assert 'element index: source must have kind = "plan" and a non-empty ref' in model_problems(
        load(planned_model), planned_model.parents[3]
    )


def test_plan_source_does_not_mask_drifted_file_evidence(
    planned_model: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    planned_model.write_text(
        planned_model.read_text() + 'evidence = [{ path = "app.py", contains = "QUERY" }]\n'
    )
    with pytest.raises(SystemExit) as failure:
        main(["views", "--check", "--root", str(planned_model.parents[3])])
    assert failure.value.code == 1
    output = capsys.readouterr().out
    assert "relation api -> index: unverified plan reference" in output
    assert "relation api -> index: app.py no longer contains 'QUERY'" in output


def test_unknown_kinds_statuses_and_endpoints_are_reported(tmp_path: Path) -> None:
    odd = _element("odd", kind="robot", status="maybe")
    edge = Relation("odd", "nowhere", "calls", "built", _evidence())
    view = View("context", "LR", ("odd", "ghost"))
    problems = model_problems(_model(odd, relations=(edge,), views=(view,)), _root(tmp_path))
    assert "element odd: unknown kind robot" in problems
    assert "element odd: unknown status maybe" in problems
    assert "relation odd -> nowhere: unknown element nowhere" in problems
    assert "view context: unknown element ghost" in problems


def test_a_view_past_the_ceiling_or_a_group_outside_its_view_is_reported(tmp_path: Path) -> None:
    elements = [_element(f"e{n}") for n in range(MAX_VIEW_ELEMENTS + 1)]
    crowded = View("crowded", "LR", tuple(e.id for e in elements))
    stray = View("stray", "LR", ("e0",), (Group("app", "App", ("e0", "e1")),))
    problems = model_problems(_model(*elements, views=(crowded, stray)), _root(tmp_path))
    assert (
        f"view crowded: {MAX_VIEW_ELEMENTS + 1} elements, ceiling {MAX_VIEW_ELEMENTS}" in problems
    )
    assert "view stray: group app holds e1, not in the view" in problems


@pytest.mark.parametrize(
    ("view_type", "plate", "count", "rejected_at"),
    [
        (None, "", 15, None),
        (None, "", 16, 15),
        ("deployment", "", 16, None),
        ("deployment", "", 40, None),
        ("deployment", "", 41, 40),
        ("deployment", "plate.svg", 15, None),
        ("deployment", "plate.svg", 16, 15),
        ("flowchart", "", 16, 15),
        ("field-guide", "", 16, 15),
    ],
)
def test_view_ceiling_depends_on_type(
    tmp_path: Path, view_type: str | None, plate: str, count: int, rejected_at: int | None
) -> None:
    root = _root(tmp_path)
    ids = [f"part-{n}" for n in range(count)]
    entries = [
        f'''[[element]]
id = "{ident}"
name = "{ident}"
kind = "container"
status = "built"
tier = {n // 5 + 1}
zone = "Services"
evidence = [{{ path = "app.py", contains = "APP" }}]
'''
        for n, ident in enumerate(ids)
    ]
    view = ["[[view]]", 'id = "map"', f"elements = {json.dumps(ids)}"]
    if view_type is not None:
        view.append(f'type = "{view_type}"')
    if plate:
        view.append(f'plate = "{plate}"')
    source = root / "architecture-model.toml"
    source.write_text("\n".join([*entries, *view]), encoding="utf-8")

    model = load(source)
    assert model.views["map"].type == (view_type or "flowchart")
    problems = model_problems(model, root)
    expected = [] if rejected_at is None else [f"view map: {count} elements, ceiling {rejected_at}"]
    assert problems == expected


def _deployment(tmp_path: Path, placement: list[tuple[int, str]]) -> Path:
    """A deployment view with one element per (tier, zone) entry, and its document."""
    root = _root(tmp_path)
    entries = [
        f'''[[element]]
id = "part-{n}"
name = "Part {n}"
kind = "container"
status = "built"
tier = {tier}
zone = "{zone}"
evidence = [{{ path = "app.py", contains = "APP" }}]
'''
        for n, (tier, zone) in enumerate(placement)
    ]
    ids = json.dumps([f"part-{n}" for n in range(len(placement))])
    view = f'[[view]]\nid = "map"\ntype = "deployment"\ndocument = "map.md"\nelements = {ids}\n'
    (root / "architecture-model.toml").write_text("\n".join([*entries, view]), encoding="utf-8")
    (root / "map.md").write_text("<!-- architecture-view: map -->\n<!-- /architecture-view -->\n", encoding="utf-8")
    return root


@pytest.mark.parametrize("zones", [1, 29])
def test_a_deployment_tier_past_15_elements_is_rejected_before_drawing(tmp_path: Path, zones: int) -> None:
    root = _deployment(tmp_path, [(1, f"Zone {n % zones}") for n in range(29)])
    before = (root / "map.md").read_text()
    problems = run(check=False, directory=root, model_path=root / "architecture-model.toml")
    assert problems == ["view map: tier 1 holds 29 elements, ceiling 15 per tier; move some to another tier"]
    assert (root / "map.md").read_text() == before


def test_a_40_element_deployment_across_tiers_draws_every_box_with_width(tmp_path: Path) -> None:
    root = _deployment(tmp_path, [(n // 5 + 1, f"Zone {n % 5}") for n in range(40)])
    model = root / "architecture-model.toml"
    assert run(check=False, directory=root, model_path=model) == []
    widths = [float(w) for w in re.findall(r'<rect[^>]* width="(-?[0-9.]+)"', "".join(
        p.read_text() for p in root.rglob("*") if p.suffix in (".md", ".svg")))]
    assert len(widths) >= 40 and min(widths) > 0
    assert run(check=True, directory=root, model_path=model) == []


def test_a_declared_fact_needs_an_element_and_a_claim_needs_a_declaration() -> None:
    model = _model(_element("prebill", facts=("mcp-server:prebill", "mcp-server:retired")))
    assert fact_problems(model, {"mcp-server:prebill", "app-resource:postgres"}) == [
        "fact app-resource:postgres: declared in configuration, on no element",
        "element prebill: claims mcp-server:retired, which no configuration declares",
    ]


def test_duplicate_ids_are_reported_and_the_first_wins(tmp_path: Path) -> None:
    source = tmp_path / "model.toml"
    source.write_text(
        '[[element]]\nid = "a"\nname = "First"\nkind = "system"\nstatus = "built"\n'
        '[[element]]\nid = "a"\nname = "Second"\nkind = "system"\nstatus = "built"\n'
        '[[view]]\nid = "v"\nelements = ["a"]\n[[view]]\nid = "v"\nelements = []\n'
    )
    model = load(source)
    assert model.elements["a"].name == "First"
    assert model.problems == ("duplicate element id a", "duplicate view id v")




def test_a_view_draws_status_shapes_and_only_the_edges_inside_it() -> None:
    app = _element("app", kind="system")
    db = _element("db", kind="store", detail='Postgres "main"')
    user = _element("user", kind="person")
    walls = _element("walls", kind="external", status="unknown")
    edges = (
        Relation("user", "app", "HTTPS", "built", _evidence()),
        Relation("app", "db", "sessions", "built", _evidence()),
        Relation("app", "walls", "which matters", "unknown", _evidence()),
        Relation("app", "elsewhere", "hidden", "built", _evidence()),
    )
    view = View("context", "LR", ("user", "app", "db", "walls"))
    text = render(_model(app, db, user, walls, relations=edges, views=(view,)), view)
    assert text.startswith("```mermaid\n")
    assert '    db[("Db<br/>Postgres #quot;main#quot;")]' in text
    assert '    user(["User"])' in text
    assert '    user -->|"HTTPS"| app' in text
    assert '    app -.->|"which matters"| walls' in text
    assert "hidden" not in text
    assert "class walls unknown" in text
    assert "classDef placeholder" not in text
    assert "dashed arrow = not built or unknown" in text
    assert "class app atlas" in text
    assert "class db platform" in text
    assert text.splitlines()[1].startswith("%%{init: ")


def test_numbered_steps_are_drawn_heavier_and_explained_below_the_view() -> None:
    user = _element("user", kind="person")
    app = _element("app", kind="system", name="atlas")
    db = _element("db", kind="store", name="Lakebase")
    edges = (
        Relation(
            "app", "db", "sessions", "built", _evidence(), step=2, note="It loads the session."
        ),
        Relation("user", "app", "HTTPS", "built", _evidence(), step=1, note="They sign in."),
        Relation("app", "user", "reply", "built", _evidence()),
    )
    view = View("context", "LR", ("user", "app", "db"), title="Context", takeaway="One app.")
    text = render(_model(user, app, db, relations=edges, views=(view,)), view)
    assert text.startswith("**Context.** One app.\n\n```mermaid\n")
    assert '    app -->|"2 · sessions"| db' in text
    assert '    app -->|"reply"| user' in text
    assert "    linkStyle 0,1 stroke:#111418" in text
    assert "dark numbered arrows = the request, in order" in text
    assert text.index("1. **HTTPS.** They sign in.") < text.index(
        "2. **Sessions.** It loads the session."
    )


def test_steps_that_skip_repeat_or_go_unexplained_are_reported(tmp_path: Path) -> None:
    a, b, c = _element("a"), _element("b"), _element("c")
    edges = (
        Relation("a", "b", "x", "built", _evidence(), step=1, note="First."),
        Relation("b", "c", "y", "built", _evidence(), step=3),
    )
    view = View("v", "LR", ("a", "b", "c"))
    problems = model_problems(_model(a, b, c, relations=edges, views=(view,)), _root(tmp_path))
    assert "view v: steps [1, 3] do not run 1 to 2" in problems
    assert "view v: step 3 (b -> c) has no note" in problems


def test_an_element_built_by_its_owner_and_one_not_built_take_different_classes() -> None:
    plugins = _element("plugins", kind="store", owner="atlas")
    walls = _element("walls", kind="container", status="placeholder")
    view = View("v", "LR", ("plugins", "walls"))
    text = render(_model(plugins, walls, views=(view,)), view)
    assert "class plugins atlas" in text
    assert "class walls placeholder" in text
    assert "amber dashed = a stand-in" in text


def test_an_unknown_owner_is_reported(tmp_path: Path) -> None:
    odd = _element("odd", owner="vendor")
    assert "element odd: unknown owner vendor" in model_problems(_model(odd), _root(tmp_path))


def test_a_group_becomes_a_subgraph_and_its_members_are_drawn_once() -> None:
    model = _model(_element("spa"), _element("api"), _element("db", kind="store"))
    view = View(
        "containers", "TB", ("spa", "api", "db"), (Group("app", "One process", ("spa", "api")),)
    )
    text = render(model, view)
    assert 'subgraph app["One process"]' in text
    assert text.count('spa["Spa"]') == 1
    assert "flowchart TB" in text


def test_only_the_text_between_markers_is_regenerated() -> None:
    end = "<!-- /architecture-view -->\n"
    document = (
        f"Intro prose.\n<!-- architecture-view: context -->\nold drawing\n{end}"
        f"Table prose.\n<!-- architecture-view: retired -->\nx\n{end}"
    )
    updated, problems = replace_views(document, {"context": "NEW\n", "containers": "C\n"})
    assert "<!-- architecture-view: context -->\n\nNEW\n\n<!-- /architecture-view -->" in updated
    assert updated.startswith("Intro prose.\n")
    assert "Table prose.\n" in updated
    assert "old drawing" not in updated
    assert problems == [
        "architecture.md: no view named retired for this document",
        "architecture.md: view containers has no markers",
    ]


def test_a_view_marked_twice_is_reported() -> None:
    block = "<!-- architecture-view: context -->\nx\n<!-- /architecture-view -->\n"
    _, problems = replace_views(block * 2, {"context": "y\n"})
    assert problems == ["architecture.md: view context is marked twice"]



def test_a_view_whose_document_is_missing_is_reported(tmp_path: Path) -> None:
    _root(tmp_path)
    model = tmp_path / "architecture-model.toml"
    model.write_text(
        '[[element]]\nid = "app"\nname = "App"\nkind = "system"\nstatus = "built"\n'
        'evidence = [{ path = "app.py", contains = "APP" }]\n'
        '[[view]]\nid = "context"\nelements = ["app"]\n'
    )
    problems = run(check=True, directory=tmp_path, model_path=model)
    assert any(p.startswith("architecture.md: no such document for views") for p in problems)


def test_a_plate_must_draw_exactly_the_elements_of_its_view(tmp_path: Path) -> None:
    (tmp_path / "plate.html").write_text('<svg><g id="app"></g><g id="legacy"></g></svg>')
    view = View("overview", "LR", ("app", "db"), plate="plate.html")
    assert plate_problems(view, tmp_path) == [
        "plate.html: does not draw db from view overview",
        "plate.html: draws legacy, which view overview does not hold",
    ]
    missing = View("overview", "LR", ("app",), plate="gone.html")
    assert plate_problems(missing, tmp_path) == ["view overview: plate gone.html does not exist"]
    assert plate_problems(View("plain", "LR", ("app",)), tmp_path) == []


def test_a_call_that_runs_throughout_is_drawn_heavy_unnumbered_and_explained_last() -> None:
    app = _element("app", kind="system", name="atlas")
    db = _element("db", kind="store", name="Lakebase")
    log = _element("log", kind="external", name="Collector")
    edges = (
        Relation(
            "app", "db", "session", "built", _evidence(), step=1, note="It locks the session."
        ),
        Relation("app", "log", "spans", "built", _evidence(), throughout=True, note="Every call."),
    )
    view = View("context", "LR", ("app", "db", "log"))
    text = render(_model(app, db, log, relations=edges, views=(view,)), view)
    assert '    app -->|"throughout · spans"| log' in text
    assert "    linkStyle 0,1 stroke:#111418" in text
    assert "throughout = runs for the whole request" in text
    assert text.index("1. **Session.**") < text.index("**Throughout: spans.** Every call.")


def test_a_call_that_runs_throughout_needs_a_note_and_no_step(tmp_path: Path) -> None:
    a, b = _element("a"), _element("b")
    both = Relation("a", "b", "x", "built", _evidence(), step=1, note="n", throughout=True)
    view = View("v", "LR", ("a", "b"))
    problems = model_problems(_model(a, b, relations=(both,), views=(view,)), _root(tmp_path))
    assert "view v: a -> b runs throughout, so it needs a note and no step" in problems
