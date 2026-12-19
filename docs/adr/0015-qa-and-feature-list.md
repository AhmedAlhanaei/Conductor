# ADR 0015: QA tries the running build before merge, and each app repository lists its features

- Status: Accepted (the owner's "File and ready." to decisions 1 to 7 as the Planner put
  them, and his "Yes to all" to decisions 8 to 10, both on 2026-12-05 and both recorded in
  the body and the Ready comment of #178).
  The rule is trust only until #180: `linked-task` does not read `qa:required` yet
- Date: 2026-12-05
- Deciders: repository owner
- Task record: #179 (slice a of #178, the top-level record)
- Amends: ADR 0012, in two points: an application repository runs release QA on the release
  candidate before its tag, and a release tag carries a changelog of the merged
  `kind:feature` records. ADR 0011, in one point: a record in scope has a second review of
  the head, the QA review; the states and who moves them do not change
- Amended by: ADR 0017 (2026-12-19): by rule QA is for the top-level record after its
  milestone, not for every feature task or sub-task (decisions 3, 4 and 8); a parent's pass
  runs on the integration branch after its last sub-issue closes and is recorded as a
  comment on the parent; the explicit label, review and verification are unchanged
- Roles: decisions grilled by the Planner (project thread "Define QA and feature tracking");
  this record written by the Implementer (a project thread)

## Context

Nothing in the workflow tries the built product the way a user would. The Implementer runs
the verification contract, `verify` runs it again in CI and the Reviewer reads the diff
against the record. A change is therefore only as tested as the tests its own record named.

No repository keeps a list of the user-facing features it has. Nothing says what an old
feature should still do after a new change, and nothing says what a release contains.

Facts read on 2026-12-05 from the default branch of each of the three application
repositories #178 covers. They are private and this repository is public, so the facts are
stated without their names, commits or deploy details; each repository's own record carries
its own.

| Application repositories | Preview or staging deploy |
| --- | --- |
| One | A staging deploy exists and the owner starts it by hand; nothing deploys on a push or a merge. A preview deploy per pull request: none found |
| Two | None: no deploy workflow and no deploy configuration; the product runs locally |

Whether that staging deploy is run from a pull request head before merge, or only from the
integration branch, is `unknown` to this record.

## Decision

The ten decisions of #178, each accepted by the owner.

1. **What is tested.** QA tests the running build, not the code: a preview or staging deploy
   where one exists, otherwise a local run on the owner's local machine.
2. **A pass has three parts.** Each acceptance criterion of the record tried by hand; the
   smoke list of the product's core flows, kept per repository; a few minutes of free
   exploration around what changed.
3. **Scope.** QA runs only where it is needed: records labelled `qa:required`, and every
   `kind:feature` record in an application repository.
   Conductor itself has none.
4. **Who, and the result.** A thread on a runtime other than the Implementer's does it. Its
   result is a native GitHub review of the head: a pass, or a request for changes that lists
   each failure as a finding. `linked-task` reads it (#180).
5. **The feature list.** Each application repository keeps `docs/features.md`, one row per
   user-facing feature: name, smoke steps, the record and pull request that added it, the
   date QA last passed it. The same file is the smoke list of decision 2.
6. **Keeping it current.** A pull request that adds or changes a feature updates its row.
   The Reviewer checks that; `linked-task` does not enforce it at first.
7. **Changelog.** A release tag gets a short changelog built from the merged `kind:feature`
   records.
8. **Task QA is before merge.** It runs on the pull request, for every record decision 3
   puts in scope. The rule decides, not a person: the Planner applies `qa:required` when
   filing a record the rule covers, and the owner may add or remove the label on any record.
9. **Release QA.** The whole smoke list of `docs/features.md` is run on the release
   candidate before a tag, which catches the combinations single tasks miss. The owner
   decides when to release (ADR 0012), and that decision triggers it.
10. **No sprint QA.** Conductor has no sprints. An owner who works in sprints ends each one
    with a release candidate, and release QA covers it.

How a pass is run and how its review is written is [`docs/qa.md`](../qa.md). The table an
application repository copies is [`docs/features-template.md`](../features-template.md).
Where either file and this record differ, this record governs and the file is corrected
through a pull request.

### The QA review

A QA review is a native GitHub review of the head commit whose first line is
`QA: <runtime>`, followed by the head SHA and the place the build ran. The first line is the
Planner's proposal in #178, mirroring `Reviewer: <runtime>` of ADR 0011; it was not among
the owner's ten decisions and #180 may change it before the check reads it.

It sits beside the Reviewer's review and does not replace it. The Reviewer reads the diff
against the record; QA tries the build against the record and the smoke list. A record can
need both, one or neither.

### States

No state is added. A QA request for changes is a review of the head requesting changes, so
the ordered rule of ADR 0011 already reads the record as Rework, and a push returns it to
Review with a new head that needs a new QA pass.

### Amendment to the release step (ADR 0012)

- An application repository's release has release QA between the owner's decision to
  release and the release tag: the whole of `docs/features.md` on the release candidate,
  recorded as `docs/qa.md` says. A failed row stops the tag; the fix lands through its own
  record and a new candidate follows.
- Conductor's own release keeps the adopter test of ADR 0012 and adds no QA (decision 3).
- Every release tag, Conductor's included, carries a changelog: the `kind:feature` records
  closed as completed since the previous release tag, one line each with the record and its
  pull request. Writing the release and its notes stays the owner's step, like the tag.

## Alternatives not taken

- **Sprint QA.** A pass at the end of each sprint. Not taken: Conductor has no sprints, and
  a second, calendar-driven pass would test the same build that release QA tests. A sprint
  that ends with a release candidate gets the same pass under decision 9.
- **QA after merge.** Trying the build on `main` once the pull request has landed, the way
  an advisory review follows the merge. Not taken: a failure found there is already on the
  integration branch, and repairing it is a revert or a new record. Before merge the same
  failure is a request for changes on an open pull request and the record reads Rework.
- **QA on every record.** Not taken: most records change no user-facing behaviour, and a
  pass costs a thread and a running build. Decision 3 keeps it to features and to records
  somebody labelled.
- **An automated end-to-end suite or a CI job as QA.** Not part of #178: QA is a thread's
  work and adds no workflow. A repository's own end-to-end tests stay in its verification
  contract.
- **`linked-task` enforcing the `docs/features.md` row.** Not at first (decision 6); the
  Reviewer checks it.

## Not decided here

- What `linked-task` accepts as a QA review, and how it tells one from the Reviewer's when
  both come from the same login: #180. The limit of #126 carries over: a review submitted
  through the owner's account by a Claude thread differs from the Implementer's only by its
  first line.
- Which review decides Rework when a Reviewer's review and a QA review of the same head
  disagree: ADR 0011 reads "the newest review of the head", which lets a later pass hide an
  earlier request for changes from the other reviewer. #180 states what the check does.
- A repository variable that puts every `kind:feature` record in scope without the label:
  proposed by the Planner in #180, not decided. Until then the label is the only fact a
  check could read, and the Planner applies it by the rule.
- Where a QA thread reaches a local build. A cloud thread cannot run the owner's local
  machine by itself; it needs his approval for a session on that computer, or he runs the
  build and the thread reads it. The pilot record shows which.
- Grouping generated release notes by `kind`: GitHub's generated notes group pull requests
  by the labels of the pull request, and Conductor puts `kind:*` on the record, not on the
  pull request. Whether pull requests get the label too is left open; the changelog is
  built from the records.
- `docs/features.md` in the application repositories after the pilot's: each under its own
  record.

## Consequences

- A `kind:feature` pull request in an application repository waits for a second thread and
  a running build before it merges. Where a repository has no deploy that build is local,
  so the wait includes the owner's computer being on and reachable.
- A product whose QA must not send live input without the owner keeps that rule: a pass
  that needs live input stops for him.
- Until #180 merges and is released, nothing in GitHub holds a pull request back for QA.
  The label, the page and the Reviewer are the only places the rule shows.
- `docs/features.md` becomes a file every feature pull request touches, so two feature
  pull requests open at once can conflict on it. One row per feature keeps that to adjacent
  lines.
- The `qa:required` label must exist in each repository that uses it. It exists in
  Conductor since 2026-12-05; creating it elsewhere is the owner's or the Planner's step.
- The page grows by the lines QA needs and no more; the rest is in `docs/qa.md`.
