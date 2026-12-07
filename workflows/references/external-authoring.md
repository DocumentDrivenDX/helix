# Externally Authored Artifacts (The Checkout Cycle)

`ddx.authoring.home` says where an instance is authored: `repo` means the
Markdown file **is** the document; `external-tool` means the document lives in
a collaboration tool and the file carries its identity plus, after a check-in,
a copy of its content. Definitions: `workflows/artifact-schema.md` (Authoring
home); practice: `workflows/conventions.md`.

- **Default to `repo`.** Choose `external-tool` only on a demonstrated need for
  heavy human manipulation of format or content (a canvas iterated live, a deck
  whose layout is the deliverable); collaboration alone is not the test. `home`
  is fixed at creation; changing it is a deliberate migration, never a side
  effect of an edit.
- **Never edit an `external-tool` body to change its content.**
  `authoring.origin` is the write surface; editing the Markdown silently forks
  the artifact and the next check-in overwrites the fork. Route the change to
  the tool and report that you did.
- **`state: checked-out` content is undependable.** Before the first check-in
  the body is identity and description only; after a later checkout it is the
  previous copy. Read `authoring.origin` when current content matters. Do not
  quote an unread live source as current. If unavailable content leaves a
  material decision unresolved, name that decision and block only affected work.
- **`state: checked-in` bodies are the read surface.** `authoring.export` is
  the committed original; `authoring.export_sha256`, when present, is its
  digest at check-in. A digest that no longer matches the export means the body
  is stale: say so and route to a fresh check-in. A missing digest means
  unknown, not mismatched.
- **`state` is terminal in neither direction.** A checked-in document returns
  to `checked-out` for its next revision, reusing `origin`, `export`, and
  `export_sha256`; checkout never deletes content the repository holds. A
  check-in is one change carrying the body, export file, digest, and `state`
  flip together. Checking in makes the content available as working intent.
- Producing a check-in body from an external document is a runtime capability.
  If the runtime offers none, say so and leave `state` alone; hand-transcribing
  and flipping `state: checked-in` claims a fidelity the repository cannot
  back.
