# ADR 0017: QA is for the top-level record and is needed to close it, not for every task

- Status: Accepted in its rule, on the owner's words of 2026-12-19 in #187 and in two
  messages of its project thread: "QA is usually for top-level issues after a milestone, not
  automatically every task or sub-task; keep explicit exceptions, review and verification",
  and "make top-level issues qa:required, with QA needed to close them, not individual tasks
  or subtasks", with task-level QA deferred and the later QA run from staging after
  deployment where an application has staging, without assuming every application does.
  The details this record adds to make that rule usable are the Implementer's proposals and
  are marked as such under "Proposed here"; the owner's merge of the pull request accepts
  them, and a change to one of them is a later record
- Date: 2026-12-19
- Deciders: repository owner
- Task record: #187 (a sub-issue of #178, the top-level record of ADR 0015)
- Amends: ADR 0015, in decisions 3, 4 and 8 and in one alternative: which records are in
  scope by rule, when a pass runs and where its result is recorded. Decisions 1, 2, 5, 6, 7,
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

1. **Top-level records are `qa:required`.** By rule the label goes on the top-level record,
   not on an individual task or sub-issue.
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

6. **Which top-level records.** A top-level record of an application repository that is
   `kind:feature`, or a `kind:tracking` parent that holds a `kind:feature` sub-issue. That
   keeps the feature scope of ADR 0015 decision 3 and moves it up one level. The Planner
   applies the label when filing. Conductor's own records have none, as before.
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
    lists, on a failure the findings, and a last line `Result: passed` or `Result: failed`.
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

- **A `kind:tracking` parent.** Answered in point 6, as the Implementer reads "top-level
  issues": a tracking parent that holds a feature sub-issue gets the label. Still open:
  whether a top-level record of another kind (`kind:bug`, `kind:chore`, `kind:ops`,
  `kind:security`) is `qa:required` by rule too. The owner's words name top-level issues
  without a kind; this record keeps the feature scope of ADR 0015 until he says otherwise.
- **A check that reads the top-level record's QA comment.** "QA needed to close them" makes
  the gap matter more and does not close it: GitHub cannot stop an issue from being closed.
  Still open, and it would be a record of its own: for example the weekly backlog report
  listing `qa:required` top-level records closed with no passing comment.
- **The `Result:` line and who runs the pass (point 14).** The clarification does not touch
  them. They stay the Implementer's proposals, like `QA: <runtime>` in ADR 0015.
- **`qa:required` on sub-issues that already carry it.** The direction is given: task-level
  QA is deferred. The act is still the owner's in each repository (point 16); this ADR and
  its pull request remove no label.

Also open: which build a given application repository uses for the pass, and who starts its
deploy, belong on that repository's own page, not here.

## Consequences

- A feature sub-issue's pull request in an application repository no longer waits for a
  second thread and a running build, unless the owner labelled it.
- A failure of a slice can reach the integration branch, and staging, and be found only at
  the milestone. Verification and review of each pull request are what stand before that.
- A labelled top-level record stays open, in Review, until a pass is recorded. Where the
  build is on staging that wait includes the owner's deploy.
- The Planner's filing rule changes: the label goes on the top-level record and its work
  goes into sub-issues, a single one where it is small. Records filed before this ADR keep
  the labels and the shape they have.
- No release of the checks is needed: the behaviour of `linked-task` is the same, and its
  tests now state the parent and sub-issue cases.
