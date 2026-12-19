# ADR 0017: QA is for the top-level record after its milestone, not for every task

- Status: Accepted in its rule (the owner's words in #187 and in the message that started
  its thread, 2026-12-19: "QA is usually for top-level issues after a milestone, not
  automatically every task or sub-task; keep explicit exceptions, review and verification").
  The details this record adds to make that rule usable are the Implementer's proposals and
  are marked as such under "Proposed here"; the owner's merge of the pull request accepts
  them, and a change to one of them is a later record
- Date: 2026-12-19
- Deciders: repository owner
- Task record: #187 (a sub-issue of #178, the top-level record of ADR 0015)
- Amends: ADR 0015, in decisions 3, 4 and 8 and in one alternative: which records are in
  scope by rule, when a pass runs and where its result is recorded. Decisions 1, 2, 5, 6, 7,
  9 and 10 stand. ADR 0011, in one point: a parent in scope for QA has its pass while it
  reads Review; no state is added and who moves each state does not change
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
reached.

## Decision

1. **The default.** By rule, QA is for a top-level record after its milestone. It is not
   applied automatically to every task or sub-task.
2. **Explicit exceptions stay.** The owner may put `qa:required` on any record, a sub-issue
   included, and may remove it from any record. A labelled record keeps the gate it has
   today.
3. **Review and verification do not change.** The verification contract, `verify`, the
   Reviewer's review and the thresholds that require one are as before, on every pull
   request. QA never stood in for any of them and still does not.

### Proposed here

The owner's words fix the three points above. The points below are what the Implementer
added so that the rule can be followed and inspected.

4. **Milestone.** The milestone of a top-level record is the point where its work is all on
   the integration branch: for a parent, every sub-issue closed, which is the state ADR 0011
   reads as Review; for a top-level record that has no sub-issues, its own pull request. A
   GitHub Milestone is not meant and none is required.
5. **Who labels.** The Planner applies `qa:required` when filing a top-level `kind:feature`
   record of an application repository, and applies it to no sub-issue by rule. Conductor's
   own records have none, as before.
6. **A parent is tried once, after its last sub-issue closes.** The pass runs on a build of
   the integration branch at a commit that contains every child's merge. It is the three
   parts of ADR 0015, with the parent's own success criteria as the criteria.
7. **Where a parent's pass is recorded.** A parent has no pull request, so there is no head
   to review. The result is one comment on the parent, in the form of a QA review: first line
   `QA: <runtime>`, then `Head:` with the 40-character SHA of the commit the build ran from,
   `Build:` with where and how it ran, the lists, and a last line `Result: passed` or
   `Result: failed`. `docs/qa.md` has the form and a worked example.
8. **A failure.** Each failure is a finding, and each finding becomes a new sub-issue of the
   parent, usually `kind:bug`. The parent then reads Implement again (ADR 0011). When those
   sub-issues close, a new pass runs on the new commit and is a new comment.
9. **Closing.** The Planner's closing report names the passing QA comment and its `Head:`
   in its evidence, and a parent labelled `qa:required` is not closed before there is one.
10. **A top-level record with no sub-issues** is closed by its own pull request. Its pass is
    task QA as ADR 0015 describes it: on the head, before merge, a native review that
    `linked-task` reads.
11. **Who runs a parent's pass.** A thread on a runtime that implemented none of the
    parent's children. Where every available runtime implemented one, the owner names the
    thread.
12. **`linked-task` does not change.** It reads the QA label on the task a pull request
    closes and nowhere else, so a parent's `qa:required` holds back no sub-issue's pull
    request, and a labelled sub-issue is held as before. `CONDUCTOR_QA_ALL_FEATURES` stays,
    off by default: a repository that sets it to `true` chooses the earlier rule, QA on
    every feature pull request, for itself.
13. **Nothing is retroactive.** No label is removed from an existing record by this ADR and
    no open pull request loses a gate. A sub-issue that carries `qa:required` today keeps
    its QA gate until the owner removes the label, which stays the owner's step.

## What this reverses

ADR 0015 listed "QA after merge" among the alternatives not taken: a failure found on the
integration branch is already merged, and repairing it is a revert or a new record. A
parent's pass under this ADR is after its children merged, so that cost is now accepted for
split work: a failure is a new sub-issue, not a request for changes on an open pull request.
What limits it is that the parent stays open, release QA still runs before any tag (decision
9 of ADR 0015), and the owner can label a risky sub-issue so that it is tried before it
merges.

## Enforcement

- A labelled record that its own pull request closes: `linked-task`, as since #180.
- A parent's pass: trust only. Nothing in GitHub stops an issue from being closed, and no
  check reads an issue comment. The Planner's closing report and, where the parent carries
  `review:required`, the Reviewer's check of the parent are where a missing pass shows.

## Alternatives not taken

- **Keep QA on every feature sub-issue.** The earlier rule. Not taken as the default, on
  the owner's words; still available per repository through `CONDUCTOR_QA_ALL_FEATURES` and
  per record through the label.
- **A pull request for the parent, so that the pass is a native review.** Not taken: a
  parent never has a pull request of its own (the page, ADR 0011), and an empty one would
  exist only to carry a review.
- **`linked-task` holding the last sub-issue's pull request for the parent's pass.** Not
  taken: the build to try does not exist until that pull request has merged, and which
  sub-issue closes last is not known when it opens.
- **Dropping task QA entirely.** Not taken: the owner asked for explicit exceptions to stay,
  and a top-level record without sub-issues still has only its pull request to be tried on.

## Not decided here

- Whether a `kind:tracking` parent that holds feature sub-issues gets the label by rule.
  This ADR gives it to a top-level `kind:feature` record only; on a tracking parent the
  label is the owner's or the Planner's call, case by case.
- Whether a check should one day read a parent's QA comment, for example before the closing
  report. None is proposed.
- The `Result:` line and the wording of point 11 are new here; like `QA: <runtime>` in
  ADR 0015 they are proposals the owner may change.
- What happens to `qa:required` on sub-issues that already carry it in the application
  repositories. Each is the owner's decision in that repository.

## Consequences

- A feature sub-issue's pull request in an application repository no longer waits for a
  second thread and a running build, unless the owner labelled it.
- A failure of a slice can reach the integration branch and be found only at the milestone.
  Verification and review of each pull request are what stand before that.
- A parent in scope stays in Review until a pass is recorded, so the closing report of such
  a parent comes later than it did.
- The Planner's filing rule changes: the label goes on the top-level feature record, not on
  its slices. Records filed before this ADR keep the labels they have.
- No release of the checks is needed: the behaviour of `linked-task` is the same, and its
  tests now state the parent and sub-issue cases.
