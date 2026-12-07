# Autonomy and Stop Triggers

HELIX expresses the policy; the runtime supplies the agency. Three levels
control how often a workflow pauses, never which activities run.

| Level | Behavior |
|---|---|
| `low` | Ask before each step and before creating each downstream artifact. Do not infer unconfirmed scope. Concern selection stays interactive. |
| `medium` (default) | Create deterministic non-conflict artifacts; pause when ambiguity or conflict blocks deterministic progress. Prompt for concern selection when none exists. |
| `high` | Create downstream artifacts without pausing unless a hard stop blocks progress; record assumptions rather than asking. Infer concern selection from the product's nature and record it as an assumption. |

## Precedence and Invariants

- **Precedence (first match wins)**: per-invocation override (the operator
  names a level in the prompt) → the `autonomy:` block in `.helix.yml` →
  default `medium`.
- **Hard-stop invariant (all levels)**: autonomy moves the pause threshold,
  never the stop floor. Stop and surface to a human when two
  higher-or-equal-authority artifacts have a material conflict that existing
  intent cannot resolve, when the next action is destructive or irreversible
  and unauthorized, or when only a human can decide.
- **Never-collapse-the-loop invariant**: every level runs the same activities;
  higher levels pause less.

## Planning-Pause Discipline

When a planning pause is required, ask the smallest decision that unlocks the
next step. Explain unfamiliar terms, offer a recommended answer with its
reason, and ask one decision at a time when choices depend on each other. Look
up facts from relevant authority; do not ask the operator to research them or
approve routine mechanical edits already authorized. Record the answer in the
existing artifact when authoring is authorized. This applies across planning
modes; `grill` retains its interview-only checkpoint and headless behavior.
Preserve `low` autonomy's per-step pauses and every required hard stop.

## Stop Triggers (`stop_at`)

Stop triggers are a hard floor at every level. The authoritative list is
`workflows/stop-triggers.yml` (floor `references/stop-triggers.yml`), six base
triggers: `marker_edit`, `cross_methodology_edge_creation`, `branch_or_merge`,
`secret_read`, `large_diff`, `apply`.

- Load `stop-triggers.yml` when the skill engages and consult it before every
  state-changing action.
- A repo may add triggers under `autonomy.stop_at_extensions:` in `.helix.yml`;
  base triggers cannot be removed.
- When a trigger matches, name the trigger and the proposed action, ask whether
  to proceed, and wait ("About to run `terraform apply` in infra/prod — should
  I proceed?"); a generic `ok?` does not satisfy the contract.
- When routing silently via `defaults.flow`, name the routing decision in the
  first text block: silent routing is allowed, unspoken routing is not.
