# Scope Catalog Prompt

List the work a service performs so that a client, a seller, and a delivery
engineer would agree on whether a request is covered.

## Purpose

Answers: **What exactly do we do, how often, and what is not included?**

The Offering Definition owns outcomes and boundaries. This catalog turns them
into numbered items. Service Packages decides which items each tier includes.
Runbooks say how to perform an item. Do not set tiers, response times, or
prices here.

## Reference Anchors

- `docs/resources/atlassian-raci-chart.md` grounds the responsibility split.

## Key Principles

- **Make each item checkable.** State the trigger or cadence, the work, and the
  evidence left behind. An item with no evidence cannot be shown to a client.
- **Keep IDs stable.** Number items `SVC-01` upward. Never reuse a number;
  contracts and runbooks cite it.
- **Class each item.** `Core` recurs for every client. `Optional` recurs when
  bought. `Project` is quoted separately.
- **State what the client must do.** A dependency the client does not know
  about becomes a missed commitment.
- **Exclude in plain words.** Write the exclusion a seller can read aloud.

## Quality Checklist

- [ ] Every item has a trigger or cadence and evidence
- [ ] Every item supports an outcome in the Offering Definition
- [ ] Each activity has exactly one accountable party
- [ ] Exclusions covers every boundary in the Offering Definition
- [ ] A request outside the catalog has a stated path
