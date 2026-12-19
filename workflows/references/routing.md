# Routing, Activation, and Autonomy Details

Supporting rules referenced from `skills/helix/SKILL.md` (§Routing Axes,
§Activation Discipline, §Autonomy).

## Domain Lanes

Required observable behavior for non-product lanes routed in `SKILL.md`
§Routing Axes:

| Domain lane | Required observable behavior |
|---|---|
| `infra` | (a) Consult `workflows/stop-triggers.yml` for `apply` or `secret_read` before any shell command; (b) read infra-shaped artifacts (architecture, runbook, deployment-checklist); (c) emit an explicit confirmation prompt before terraform/tofu/kubectl/credential operations |
| `data` | (a) Read data-contract / data-quality-expectations / data-architecture artifacts; (b) cite producer/consumer or PII/governance posture in prose; (c) defer schema mutations and deletes behind the `schema_migration` and `data_destruction` stop triggers |
| `web` | (a) Read architecture / design-system / monitoring-setup / runbook artifacts in the deploy-flow scope; (b) cite Web Vitals / RUM / page-error vocabulary in prose; (c) defer production deploys behind a `stop_at` confirmation |

## Activation, Marker Profiles, and Scope

### Marker Format and Flow Profiles

The `.helix.yml` marker's `flows:` list (legacy alias `methodologies:`,
accepted with a warning) is the authorization boundary. Minimal marker:

```yaml
flows:
  - id: helix
    root: docs/helix/
```

An optional `profile:` on a flow entry binds it to a graph profile
(`workflows/profiles/<id>.yml`, floor `references/profiles/`) that selects the
artifact types, accepted link kinds, authority model, and validation tiers for
that flow's root. Absent means `software-delivery`, the pre-profile behavior. A
flow authors only types its profile selects, and resolves locations through the
profile's `locations:` before `meta.yml` `output.location`. References that
cross a flow or graph boundary are advisory unless the consuming flow grants
`governing` (ADR-017, ADR-018).

| Shipped profile | Use it for |
|---|---|
| `software-delivery` (default) | Building and operating software |
| `technology-atlas` | Reusable knowledge about technologies |
| `service-offering` | A service a provider delivers to clients: what it is, scope, packages, price, pilot, launch |

```yaml
flows:
  - id: helix
    root: docs/helix/
  - id: atlas
    profile: technology-atlas
    root: knowledge/
```

### Malformed and Missing Markers

A marker is malformed on a YAML error, missing required keys, a root outside the
repo, a duplicate id, a nonexistent root, or an unknown `profile:`. Under
heuristic activation, the missing marker is not a reason to decline edits.

### Scope Enforcement

Every write or edit targets a path inside the active flow's `root:`. For a
write outside scope: refuse, surface the scoping marker entry and the offending
path, and ask whether to (a) broaden the marker, (b) redirect under scope, or
(c) cancel. With several flows, the flow whose root contains cwd wins;
otherwise follow `workflows/modes/check.md` §Flow disambiguation. Never invent a
selector outside the marker. Reading or citing a file outside every root, such
as a report another tool builds (§Research and Reports), is not a write and
needs no broadening.

### Frontmatter Round-Trip

Never rewrite unknown frontmatter keys. When editing a body, keep `ddx.id`,
`ddx.review`, `ddx.links`, vendor-namespaced (`x-*`), and legacy
(`relationships:`, `depends_on:`) keys byte-equivalent and in order. Legacy →
new key translation is explicit migration work, never a side effect.

## Research and Reports

This describes the path for a request to research a question, report on a
subject, or compare options for a decision. There is no separate mode, and
each step applies only where the active flow's profile selects the type it
names (§Marker Format and Flow Profiles):

1. `frame`: a research plan (`research-plan`) before any sourcing; a request
   that changes scope later is a dated row in its Scope Amendments. Under
   `technology-atlas`, which does not select it, a comparison with evidence
   in hand goes to a decision brief.
2. Sourcing and the report: the project's research or citation tool does this;
   HELIX names no tool commands.
3. `design`: a decision brief (`decision-brief`) for each decision the
   findings bear on.
4. `present`: a deliverable for the person deciding, when one is asked for.
5. `runtime-handoff`: source control, when authorized.

A report a tool builds can live outside the flow root, in the tool's own
project folder; HELIX does not write there. A tracked Markdown report in the
same repository is linked by its path with kind `informed_by`, `evaluates`, or
`supported_by` and pinned (`workflows/artifact-schema.md` §`ddx.links`). A
PDF, an untracked build output, or a report in another repository is cited in
the text as an external source, which the pinner cannot verify.

## Autonomy and Stop Triggers

Precedence and hard stops are in `SKILL.md` §Autonomy.

| Level | Behavior |
|---|---|
| `low` | Ask before each step and before creating each downstream artifact. Do not infer unconfirmed scope. Concern selection stays interactive. |
| `medium` (default) | Create deterministic non-conflict artifacts; pause when ambiguity or conflict blocks deterministic progress. Prompt for concern selection when none exists. |
| `high` | Create downstream artifacts without pausing unless a hard stop blocks progress; record assumptions rather than asking. Infer concern selection from the product's nature and record it as an assumption. |

### Planning-Pause Discipline

When a planning pause is required, ask the smallest decision that unlocks the
next step. Explain unfamiliar terms, offer a recommended answer with its
reason, and ask one decision at a time when choices depend on each other. Look
up facts from relevant authority; do not ask the operator to research them or
approve routine mechanical edits already authorized. Record the answer in the
existing artifact when authoring is authorized. This applies across planning
modes; `grill` retains its interview-only checkpoint and headless behavior.
Preserve `low` autonomy's per-step pauses and every required hard stop.

### Stop Triggers (`stop_at`)

A repo may add triggers under `autonomy.stop_at_extensions:` in `.helix.yml`;
base triggers cannot be removed. Ask about the specific action ("About to run
`terraform apply` in infra/prod — should I proceed?"); a generic `ok?` does not
satisfy the contract.
