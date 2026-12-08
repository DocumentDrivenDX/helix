# Activation, Marker Profiles, and Scope

Detailed activation rules referenced from `skills/helix/SKILL.md` §Activation
Discipline.

## Marker Format and Flow Profiles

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

```yaml
flows:
  - id: helix
    root: docs/helix/
  - id: atlas
    profile: technology-atlas
    root: knowledge/
```

## Malformed and Missing Markers

A marker is malformed on a YAML error, missing required keys, a root outside the
repo, a duplicate id, a nonexistent root, or an unknown `profile:`. Under
heuristic activation, the missing marker is not a reason to decline edits.

## Scope Enforcement

Every write or edit targets a path inside the active flow's `root:`. For a
write outside scope: refuse, surface the scoping marker entry and the offending
path, and ask whether to (a) broaden the marker, (b) redirect under scope, or
(c) cancel. With several flows, the flow whose root contains cwd wins;
otherwise follow `workflows/modes/check.md` §Flow disambiguation. Never invent a
selector outside the marker.

## Frontmatter Round-Trip

Never rewrite unknown frontmatter keys. When editing a body, keep `ddx.id`,
`ddx.review`, `ddx.links`, vendor-namespaced (`x-*`), and legacy
(`relationships:`, `depends_on:`) keys byte-equivalent and in order. Legacy →
new key translation is explicit migration work, never a side effect.
