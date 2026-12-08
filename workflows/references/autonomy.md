# Autonomy and Stop Triggers

Precedence and the hard stops are in `skills/helix/SKILL.md` §Autonomy. This
file holds the level detail and how to ask.

| Level | Behavior |
|---|---|
| `low` | Ask before each step and before creating each downstream artifact. Do not infer unconfirmed scope. Concern selection stays interactive. |
| `medium` (default) | Create deterministic non-conflict artifacts; pause when ambiguity or conflict blocks deterministic progress. Prompt for concern selection when none exists. |
| `high` | Create downstream artifacts without pausing unless a hard stop blocks progress; record assumptions rather than asking. Infer concern selection from the product's nature and record it as an assumption. |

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

A repo may add triggers under `autonomy.stop_at_extensions:` in `.helix.yml`;
base triggers cannot be removed. Ask about the specific action ("About to run
`terraform apply` in infra/prod — should I proceed?"); a generic `ok?` does not
satisfy the contract.
