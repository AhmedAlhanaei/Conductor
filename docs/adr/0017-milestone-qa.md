# ADR 0017: QA is for the top-level record and is needed to close it, not for every task

- Status: Accepted in its rule, on the owner's words of 2026-12-19 in #187 and in two
  messages of its project thread: "QA is usually for top-level issues after a milestone, not
  automatically every task or sub-task; keep explicit exceptions, review and verification",
  and "make top-level issues qa:required, with QA needed to close them, not individual tasks
  or subtasks", with task-level QA deferred and the later QA run from staging after
  deployment where an application has staging, without assuming every application does;
  and, on the question this record first left open, that he said top-level issues without
  limiting the kind: top-level bug, chore, ops, security and tracking records as well as
  features default to `qa:required`, tasks and sub-issues do not.
  The details this record adds to make that rule usable are the Implementer's proposals and
  are marked as such under "Proposed here"; the owner's merge of the pull request accepts
  them, and a change to one of them is a later record
- Date: 2026-12-19
- Deciders: repository owner
- Task record: #187 (a sub-issue of #178, the top-level record of ADR 0015)
- Amends: ADR 0015, in decisions 3, 4 and 8 and in one alternative: which records are in
  scope by rule (every top-level record of an application repository, of any kind, and no
  sub-issue), when a pass runs and where its result is recorded. Decisions 1, 2, 5, 6, 7,
  9 and 10 stand. ADR 0011, in one point: a parent in scope for QA has its pass while it
  reads Review and is not closed before it; no state is added and who moves each state does
  not change
- Roles: this record written by the Implementer (a project thread)

## Context

ADR 0015 put every `kind:feature` record of an application repository in scope for QA,
sub-issues included: the Planner applied `qa:required` when filing, and `linked-task` (#180)
then held each such pull request until a thread on another runtime had tried a running build
of its head.

A top-level feature is usually split into several sub-issues. Under that rule each slice
waited for its own running build and its own second thread, although a slice is often not
something a user can try alone, and the same flows were tried again for the next slice. The
owner's finding from an application repository, recorded in #187, is that the per-sub-issue
gate is the wrong default: QA belongs to the top-level record, once, when its milestone is
reached. In that repository the build to try is a staging deploy, which exists only after
the work has merged and the owner has deployed it, so a gate on each pull request before
merge could not use it.

## Decision

The owner's decisions.

1. **Top-level records are `qa:required`, whatever their kind.** By rule the label goes on
   every top-level record of an application repository: `kind:feature`, `kind:bug`,
   `kind:chore`, `kind:ops`, `kind:security` and a `kind:tracking` parent alike. It does not
   go on an individual task or sub-issue. This widens ADR 0015 decision 3, which named
   feature records only.
2. **QA is needed to close it.** A top-level record labelled `qa:required` is not closed as
   completed before a passing QA result is recorded on it.
3. **Task-level QA is deferred to one later pass.** The pass runs after the record's work
   has merged. Where the application has a staging deploy, it runs from staging after
   deployment. The policy assumes no staging: an application without one runs the pass on a
   local run of the integration branch, as ADR 0015 decision 1 already allows.
4. **Explicit exceptions stay.** The owner may put `qa:required` on any record, a sub-issue
   included, and may remove it from any record. A labelled record that its own pull request
   closes keeps the gate it has today.
5. **Review and verification stay separate and do not change.** The verification contract,
   `verify`, the Reviewer's review and the thresholds that require one are as before, on
   every pull request. QA never stood in for any of them and still does not.

### Proposed here

The points below are what the Implementer added so that the rule can be followed and
inspected.

6. **Who labels, and where.** The Planner applies the label when filing a top-level record
   of an application repository, or at Ready on one somebody else filed. Conductor's own
   records have none, as ADR 0015 decision 3 says: this repository is documentation and
   checks, with no build to try. That limit is kept from ADR 0015, not decided anew; see
   "Limitations".
7. **Milestone.** The milestone of a top-level record is the point where its work is all on
   the integration branch: every sub-issue closed, which is the state ADR 0011 reads as
   Review. A GitHub Milestone is not meant and none is required.
8. **The order.** The sub-issues' pull requests merge, each with its own verification and
   review. Where there is a staging deploy, the owner deploys a commit that contains every
   child's merge; a deploy is never a session's step. QA runs on that build. The result is
   recorded on the top-level record. The record closes on a pass.
9. **A top-level record keeps its work in sub-issues**, a small one in a single sub-issue.
   The page already says a parent's own work is filed as its sub-issue and a parent never
   has a pull request of its own. Its pull requests then close sub-issues, so the record
   stays open through the merge and any deploy, and QA can run afterwards.
10. **Where the pass is recorded.** A parent has no pull request, so there is no head to
    review. The result is one comment on the top-level record, in the form of a QA review:
    first line `QA: <runtime>`, then `Head:` with the 40-character SHA of the commit the
    build was made from, `Build:` with where it ran, `Covers:` with the sub-issues, the
    lists, on a failure the findings, and a last line `Result:` with `passed`, `failed` or
    `not run`.
    `docs/qa.md` has the form and a worked example. Only the thread that ran the pass writes
    it.
11. **A failure.** Each finding becomes a new sub-issue of the record, usually `kind:bug`.
    The record then reads Implement again (ADR 0011). When those sub-issues close, and after
    a new deploy where the build is on staging, a new pass runs on the new commit and is a
    new comment.
12. **Closing.** The Planner's closing report names the passing QA comment and its `Head:`
    in its evidence.
13. **A labelled record that its own pull request closes** (a sub-issue the owner labelled,
    or a labelled top-level record that was given no sub-issue) is held by `linked-task`
    until a QA review of the head, as ADR 0015 describes: before merge, on a build of that
    head.
14. **Who runs a top-level record's pass.** A thread on a runtime that implemented none of
    its children. Where every available runtime implemented one, the owner names the thread.
15. **`linked-task` does not change.** It reads the QA label on the task a pull request
    closes and nowhere else, so a top-level record's `qa:required` holds back no sub-issue's
    pull request, and a labelled sub-issue is held as before. `CONDUCTOR_QA_ALL_FEATURES`
    stays, off by default: a repository that sets it to `true` chooses the earlier rule, QA
    on every feature pull request, for itself.
16. **Nothing is retroactive.** No label is removed from an existing record by this ADR and
    no open pull request loses a gate. A sub-issue that carries `qa:required` today keeps
    its QA gate until the owner removes the label, which stays the owner's step. Deferring
    task-level QA in a repository whose sub-issues are already labelled therefore takes that
    step from its owner.

### QA evidence for work with nothing new to run

With every kind in scope, some passes are for work a user cannot see: a chore, a change to
the build or to operations, a hardening. The pass keeps its three parts and reads no diff.
Criteria that can be observed in something that runs are tried there. A criterion that
names only a test or an inspection is marked not QA's, with the place its evidence is (the
`verify` run, the Reviewer's review); QA neither repeats nor claims it. The smoke list, run
whole on a build that contains the change, is the main evidence that the product still does
what it did. The result is `passed` only when something was run and nothing failed. Where
nothing could be run, the comment ends `Result: not run`, which is not a pass and does not
let the record close; the owner decides, by removing the label from that record or by
naming what should be run. `docs/qa.md` has the detail. The third result value and this
paragraph are the Implementer's proposals.

## Limitations

Stated here so that the rule is not narrowed silently.

- **A top-level record closed by its own pull request.** Many records stand alone and are
  closed by one pull request. With the label on every top-level record, `linked-task`
  holds each such pull request until a QA review of its head, which is QA before merge and
  needs a build of that head; it cannot be the staging pass after deployment. To get the
  later pass, the record's work is filed as a sub-issue (point 9). This is a real change in
  how small top-level records are filed in application repositories, and it costs one more
  issue per record.
- **Nothing applies the label.** No form, workflow or check puts `qa:required` on a new
  top-level record. It is the Planner's step, and a record filed without it is not held by
  anything.
- **Nothing holds the close.** GitHub cannot stop an issue from being closed, and no check
  reads the QA comment. "QA is required to close" is kept by the Planner's closing report,
  by the owner and, on a `review:required` parent, by the Reviewer. No enforcement workflow
  is added by this record, on the owner's instruction.
- **`Result: not run`.** A record whose work cannot be run at all has no pass to record.
  This ADR does not invent one: it leaves the record open for the owner.
- **Conductor's own records.** Out of scope, as in ADR 0015. An adopter that is itself
  documentation only is in the same position and would need the owner's rule for it.
- **`kind:security` records.** A QA pass is not a security review and proves no absence of
  a hole; it shows only that the criteria the record states behave as stated.
- **Existing records.** Nothing is retroactive (point 16): top-level records filed before
  this ADR are not labelled by it, and sub-issues that carry the label keep their gate
  until the owner removes it.

## What this reverses

ADR 0015 listed "QA after merge" among the alternatives not taken: a failure found on the
integration branch is already merged, and repairing it is a revert or a new record. A
top-level record's pass under this ADR is after its children merged, so that cost is now
accepted: a failure is a new sub-issue, not a request for changes on an open pull request.
What limits it is that the top-level record stays open until a pass, release QA still runs
before any tag (decision 9 of ADR 0015), and the owner can label a risky sub-issue so that
it is tried before it merges.

## Enforcement

- A labelled record that its own pull request closes: `linked-task`, as since #180.
- A top-level record's pass, and not closing before one: trust only. Nothing in GitHub
  stops an issue from being closed, and no check reads an issue comment. The Planner's
  closing report and, where the record carries `review:required`, the Reviewer's check of
  the parent are where a missing pass shows.

## Alternatives not taken

- **Keep QA on every feature sub-issue.** The earlier rule. Not taken as the default, on
  the owner's words; still available per repository through `CONDUCTOR_QA_ALL_FEATURES` and
  per record through the label.
- **A pull request for the parent, so that the pass is a native review.** Not taken: a
  parent never has a pull request of its own (the page, ADR 0011), and an empty one would
  exist only to carry a review.
- **`linked-task` holding the last sub-issue's pull request for the pass.** Not taken: the
  build to try does not exist until that pull request has merged and, where there is
  staging, been deployed; and which sub-issue closes last is not known when it opens.
- **Requiring a staging deploy for QA.** Not taken: the owner's words rule it out, and some
  application repositories have none.
- **Dropping task QA entirely.** Not taken: the owner asked for explicit exceptions to stay.

## Not decided here

The four questions the first version of this record left open, read against the owner's
clarification.

- **A `kind:tracking` parent, and the other kinds.** Answered by the owner (decision 1):
  every top-level record, whatever its kind.
- **A check that reads the top-level record's QA comment.** "QA needed to close them" makes
  the gap matter more and does not close it: GitHub cannot stop an issue from being closed.
  Still open, and it would be a record of its own; none is filed or added here.
- **The `Result:` line, its `not run` value and who runs the pass (point 14).** The
  clarification does not touch them. They stay the Implementer's proposals, like `QA: <runtime>` in ADR 0015.
- **`qa:required` on sub-issues that already carry it.** The direction is given: task-level
  QA is deferred. The act is still the owner's in each repository (point 16); this ADR and
  its pull request remove no label.

Also open: which build a given application repository uses for the pass, and who starts its
deploy, belong on that repository's own page, not here.

## Consequences

- A sub-issue's pull request in an application repository no longer waits for a second
  thread and a running build, unless the owner labelled it.
- Every top-level record of an application repository now waits for a pass before it
  closes, including kinds that had no QA before. That is more passes on top-level records
  and fewer on slices.
- A failure of a slice can reach the integration branch, and staging, and be found only at
  the milestone. Verification and review of each pull request are what stand before that.
- A labelled top-level record stays open, in Review, until a pass is recorded. Where the
  build is on staging that wait includes the owner's deploy.
- The Planner's filing rule changes: the label goes on the top-level record and its work
  goes into sub-issues, a single one where it is small. Records filed before this ADR keep
  the labels and the shape they have.
- No release of the checks is needed: the behaviour of `linked-task` is the same, and its
  tests now state the parent and sub-issue cases.
