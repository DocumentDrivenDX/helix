---
title: Define a Service Offering
weight: 7
---

A service offering is a service you deliver to clients on a recurring basis,
such as running their databases or their office networks. Selling one takes
agreement on what the service commits to, what is excluded, who does the work,
and what it costs. This page is for a team that already uses HELIX and wants to
keep those decisions as governed documents. After reading it, you can set up an
offering flow, ask an agent for each document in order, and check what it wrote.

## Set up the flow

Add an entry with the `service-offering` profile to `.helix.yml` and create the
folder it names:

```yaml
flows:
  - id: offering
    profile: service-offering
    root: docs/offering/
```

A profile selects which artifact types a flow uses and where they live. Your
existing flows need no edit. A flow with no profile uses `software-delivery`,
which selects every artifact type, so the ten service types are available there
too, under `docs/helix/`. One flow holds one offering. For a second offering, add another entry with its own `id` and
`root`.

## Ask for the documents in order

Give the agent the facts you have and name the document:

```text
/helix frame the offering definition for our database care service
```

The agent reads the type's prompt and template and the documents above it, then
writes the file under the flow root. It should mark a missing figure or rate as
an assumption or an open question. If it invents one, reject the draft.

| Order | Artifact type | Question it answers | File |
| --- | --- | --- | --- |
| 1 | `market-analysis` | Is the opportunity real, and how big? | `discover/market-analysis.md` |
| 2 | `competitive-analysis` | What else can buyers choose? | `discover/competitive-analysis.md` |
| 3 | `buyer-persona` | Who buys, what starts a purchase, and what stops it? | `discover/buyer-personas.md` |
| 4 | `business-case` | Should we invest? | `discover/business-case.md` |
| 5 | `offering-definition` | What is the service, for whom, and what does it commit to? | `define/offering-definition.md` |
| 6 | `scope-catalog` | What exactly do we do, and what is excluded? | `define/scope-catalog.md` |
| 7 | `risk-and-access-model` | What can we touch, who approves it, and what could go wrong? | `define/risk-and-access-model.md` |
| 8 | `delivery-model` | Who does the work, and how many clients can we serve? | `design/delivery-model.md` |
| 9 | `service-packages` | What can a client buy, and what service levels bind us? | `design/service-packages.md` |
| 10 | `pricing-model` | What do we charge, and does it make money? | `design/pricing-model.md` |
| 11 | `pilot-plan` | What must be true before we sell widely? | `pilot/pilot-plan.md` |
| 12 | `runbook` | How is one procedure performed and recovered? | `operate/runbooks/` |
| 13 | `engagement-template` | What do we send or complete at each client stage? | `operate/engagement/` |
| 14 | `go-to-market-plan` | Who do we approach first, and how? | `launch/go-to-market-plan.md` |
| 15 | `deliverable` | What do buyers and sponsors read? | `launch/deliverables/` |

You do not need all fifteen to start. The offering definition and the scope
catalog are enough to settle most arguments about what the service is.

## Know which document wins

The offering definition governs every document after it, and from there earlier
documents govern later ones. Documents 1 to 4 are evidence: they establish facts
and the decision to invest, not what the service is. When evidence contradicts
the offering definition, correct the definition first, then the documents below
it. Expect to loop, because pilot results often change scope and price.

The scope catalog numbers each item of work `SVC-01`, `SVC-02`, and so on.
Packages, access, effort, runbooks, and contracts cite those numbers.

Runbooks in this flow cover one procedure each, such as a monthly restore test.
They set `scope: procedure` in the frontmatter, which replaces the alert and
incident sections of a system runbook with steps, checks, and what to do when a
step fails.

## Share packages, not cost

Keep all the offering documents together under the flow root, including the
business case, pricing model, and go-to-market plan. Packages and price are
separate documents so that you can send a buyer the packages without cost and
margin. The types also ask for roles and account profiles instead of client names.

## Record the pilot result before you change a claim

When the pilot ends, enter the actual result for each measure in the pilot plan,
with its evidence. Then record the decision, who made it, and when. Change sales
claims only after that: the offering definition first, then the go-to-market plan.

The go-to-market plan compares the clients you plan to start each month with the
onboarding slots in the delivery model. Check that table before you promise a
start date.

## Check a document

Run `validate-instance.py`, which ships beside the skill, on the file. It blocks
a missing section, a scope catalog with no numbered items, and leftover markers
such as `TBD`. Bracketed template text gets a warning. The validator reads one
document at a time, so it does not check that a package cites a real `SVC`
number or that a price matches its cost. Ask the skill to `align` the flow for
those comparisons, and review the result.

## Next steps

- Read [Multiple Flows and Microsites](/use/multiple-flows/) to keep an offering beside a product in one repository.
- Browse [Artifact Types](/artifact-types/) for the template, prompt, and worked example of each type. The examples for the ten service types describe one fictional service from buyer to launch.
- Use [Decks and Briefs](/use/decks-and-briefs/) to turn the packages into something a buyer reads.
