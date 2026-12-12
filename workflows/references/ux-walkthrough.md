# Running-app usability walkthrough

Walk a running app or clickable prototype along its user journeys to find
usability problems. This complements automated UX coverage in
[ux-evidence.md](ux-evidence.md) and moderated testing with participants in
`workflows/activities/01-frame/artifacts/research-plan/prompt.md`.

## Ground rules

1. **Report only.** Do not edit app code or governing documents during a
   walkthrough. Route accepted fixes through `evolve` or the improvement
   backlog.
2. **Governing docs set intent.** Derive journeys from user stories, user
   flows, or journey maps rather than inventing criteria. If governing docs
   conflict, note the conflict and qualify dependent findings.
3. **No false passes.** Mark any unwalked journey, unreached state, or skipped
   check as `not assessed` or `blocked` with its reason. Passing tests or a
   clean visual pass do not prove usability or accessibility compliance.
4. **Label every finding's basis.** Distinguish **observed** (seen in the
   running app), **heuristic** (a usability principle proposed as a new
   criterion), and **real-user** (evidence from people, never claimed from an
   agent walkthrough). Questions of comprehension, trust, or time saved require
   real participants; list them as open validation work.
5. **Stay safe and bounded.** Run only against local or staging environments
   with seeded test data, resetting data between scenarios. Never trigger
   payments, outbound messages, production approvals, or deletion of real data;
   stop before any restricted or unapproved data-changing action and record the
   step as `blocked`. Bound the pass by agreed journeys and time or step
   limits, and report what remains unwalked.
6. **Inspect what renders.** Examine the rendered view and the accessibility
   tree together; do not judge layout, visual hierarchy, or contrast from DOM
   text alone.

## Method

1. **Scope and baseline.** Select the journeys, user roles, and states (normal,
   empty, loading, error, alternate paths) from governing stories and flows.
   Keep any known test failures visible as baseline context.
2. **Walk in place.** Start through normal navigation, reset fixtures between
   scenarios, and step through each journey without reloading mid-flow. At each
   significant step, record the action taken, state reached, rendered
   observation, and accessibility-tree check. Induce failures only through safe
   fixtures or mocks.
3. **Run the heuristic pass.** Check every walked screen against the thirteen
   heuristics below and record either a finding or that the screen was checked
   with no finding. List unwalked screens as not inspected, never as clean.
4. **Report findings.** Group findings by journey, state, and step (with
   journey-wide issues under the journey or state). Write one finding per user
   problem:
   - problem and recommended fix in plain language, free of internal jargon,
   - what it breaks (a governing acceptance criterion, or a named heuristic
     proposed as a new criterion),
   - observed evidence (step, state, visual or accessibility detail) and basis,
   - priority, confidence, and any question that requires real users.

### Priority

- **P0**: blocks a critical task, loses data, or allows a consequential action
  without its control.
- **P1**: major friction or failed recovery in an important journey, or a
  serious access barrier with a limited workaround.
- **P2**: material clarity, efficiency, or consistency problem with a
  workaround.
- **P3**: polish.

Within a band, order by journey importance and breadth, then effort and
dependencies. Treat a low-confidence P0 or P1 concern as validation work:
neither downgrade it nor state it as proven harm.

## Heuristics

Check every walked screen against Nielsen Norman Group's 10 Usability
Heuristics for User Interface Design and three journey-level checks:

1. **Visibility of system status** — keep users informed of what is happening
   through timely feedback.
2. **Match between the system and the real world** — use the users' language
   and concepts rather than internal terms.
3. **User control and freedom** — provide clear exits, cancel, and undo from
   unwanted states.
4. **Consistency and standards** — follow platform and internal conventions so
   words and actions mean the same thing throughout.
5. **Error prevention** — prevent slips and mistakes before they happen, or
   confirm high-impact actions.
6. **Recognition rather than recall** — keep options, context, and state
   visible so users do not have to remember information across views.
7. **Flexibility and efficiency of use** — support frequent users with
   streamlined paths without cluttering the default flow.
8. **Aesthetic and minimalist design** — omit irrelevant information that
   competes with the task.
9. **Help users recognize, diagnose, and recover from errors** — state problems
   in plain language, explain why, and offer a constructive next step.
10. **Help and documentation** — provide concise, task-focused help where
    needed.
11. **Journey error prevention and recovery** — prevent failures at steps that
    can fail and let users recover in place without restarting the journey.
12. **Information hierarchy** — present a screen's content in priority order so
    primary information and actions appear first.
13. **Navigation complexity** — keep the journey to no more moves or detours
    than its shortest clear path.

## AI journeys

For any journey involving generative, assistant, or agentic AI features, walk
three scenarios and reset test data between them:

- **Normal**: walk the task as intended. Check that AI output is clearly
  distinguishable from user or system data, progress is visible, and the user
  can inspect, stop, or adjust the result.
- **Error-prone**: trigger an ambiguous, blocked, or failing request through a
  safe fixture or mock. Check that the error appears in place where the step
  failed, that the user can retry, edit, regenerate, or undo without restarting
  the journey, and that their request stays editable rather than being lost. If
  no safe fixture or mock can trigger a failure, record the scenario as
  `blocked` with its reason rather than skipping it silently.
- **Risky**: walk up to a high-impact or irreversible step (such as sending
  messages, deleting data, payments, external mutations, or approvals). Verify
  that an explicit approval prompt appears before the action; record the
  prompt, choose Deny, and stop — never approve a high-impact AI action in any
  scenario. If the risky step can be reached with no approval gate on screen,
  stop before taking the action and report the missing gate as a P0 or P1
  finding.
