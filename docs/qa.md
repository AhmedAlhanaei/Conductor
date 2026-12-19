# QA

Reference for the QA step of [ADR 0015](adr/0015-qa-and-feature-list.md), as
[ADR 0017](adr/0017-milestone-qa.md) amends it. The page and the ADRs govern; this file is
the detail they point to. QA tries the running build the way a user
would. It reads no diff: that is the Reviewer's work.

## Which records

A record labelled `qa:required`, in any repository. The label is the one fact to look for.

- **By rule**: a top-level `kind:feature` record of an application repository. The Planner
  applies the label to it when filing. QA is for the top-level record after its milestone,
  so the Planner applies the label to no sub-issue.
- **By exception**: any record the owner labels, a sub-issue included. The owner may also
  remove the label from any record.
- Conductor's own records: none.
- A label that a record already carried before ADR 0017 stays until the owner removes it.

Review and verification are separate and unchanged: every pull request runs the
verification contract and gets the review its record requires, labelled for QA or not.

A parent and its sub-issues, as the Planner files them in an application repository:

| Record | Labels the Planner applies | QA |
| --- | --- | --- |
| #300 Saved searches (top-level, will be split) | `P2`, `kind:feature`, `qa:required` | one pass after #301 to #303 are closed, recorded as a comment on #300 |
| #301 Save a search (sub-issue of #300) | `P2`, `kind:feature` | none; its pull request needs `verify` and any required review |
| #302 List and open saved searches (sub-issue) | `P2`, `kind:feature` | none |
| #303 Delete a saved search (sub-issue) | `P2`, `kind:feature`, and `qa:required` added by the owner | task QA on its pull request before merge, by exception; `linked-task` holds it |
| #310 Export as CSV (top-level, not split) | `P2`, `kind:feature`, `qa:required` | task QA on its own pull request before merge |

## When

- **Milestone QA**: on a labelled parent, once, after its last sub-issue closes and the
  parent reads Review. The build is the integration branch at a commit that contains every
  child's merge. This is the default for split work.
- **Task QA**: on a labelled record that its own pull request closes (a top-level record
  that was not split, or a sub-issue the owner labelled): on the open pull request, on its
  current head, before merge. A push makes a new head, and a new head needs a new pass.
- **Release QA**: on the release candidate, after the owner decided to release and before
  the release tag (ADR 0012).
- There is no sprint QA. A sprint that ends with a release candidate gets release QA.

## Who

For task QA, a thread on a runtime other than the one the pull request names as the
Implementer's. For milestone QA, a thread on a runtime that implemented none of the parent's
children; where every available runtime implemented one, the owner names the thread. It
never pushes to a branch, never fixes a failure itself, never edits a pull request and
never merges. It may be the same thread as the Reviewer only when it submits two separate
results, one for each job.

## Where the build runs

1. A preview or staging deploy of the head, where the repository has one. Starting a deploy
   is the owner's step unless the repository's own page says otherwise.
2. Otherwise a local run of the head, started by the commands in the repository's README,
   on the owner's local machine. A thread reaches that computer only with the owner's
   approval; without it, the owner starts the build and the thread works against it.

Stop and ask the owner when a pass needs a deploy, a credential, spending or live input
(anything that acts on a real account or a real customer). Say in the review where the build
ran and at which commit; a pass against any other commit than the head is not a pass of that
head. For milestone QA the commit is one on the integration branch that contains every
child's merge; a pass of an earlier commit is not a pass of the milestone.

## The three parts of a pass

1. **The record's acceptance criteria.** Try each numbered criterion by hand in the running
   build. On a parent these are its success criteria, not each child's. A criterion that
   names only a test or an inspection of a file is not QA's: say so and leave it to the
   Reviewer.
2. **The smoke list.** The rows of the repository's `docs/features.md`, on the build under
   test: the file is kept short enough to run whole. Follow the smoke steps as written; a
   step that can no longer be followed is a finding against the row. A repository without
   the file has no smoke list yet: say so in the review.
3. **Exploration.** A few minutes around what changed: the neighbouring screens, an empty
   input, a repeat, a back and a reload. Report what was tried, not only what failed.

After a pass, the "Last QA pass" date of each row that was run belongs in
`docs/features.md`. QA does not push: for task QA the review names the rows and the
Implementer's next push, or the next feature pull request, carries the dates; for milestone
and release QA the owner or a record's pull request writes them.

## The QA review

Task QA is one native GitHub review of the head commit. The first line is exact:

```text
QA: <runtime>
```

`<runtime>` is the assistant and surface that ran the pass, for example `Codex cloud` or
`Claude Code`. The body follows, in this order:

```text
QA: <runtime>
Head: <40-character SHA>
Build: <preview or staging URL, or "local on <computer>", and how it was started>

Criteria
1. <passed | failed | not QA's (test or inspection only)>: <what was tried and seen>
2. ...

Smoke list
- <feature row>: <passed | failed>

Exploration
- <what was tried>: <what was seen>
```

- **Pass**: a review that requests no changes, with every criterion and every smoke row
  that was run marked passed. Where the platform does not let the login approve, a pass is a
  comment review.
- **Request for changes**: when anything failed. After the lists, one finding per failure:

```text
Findings
1. <criterion number or feature row>: steps to reproduce; expected; seen.
```

Anything outside the record's scope is a proposal with a suggested priority at the end of
the review, not a reason to request changes. A QA pass says the build behaves as the record
and the smoke list say; it is never the owner's Merge gate and never the Reviewer's review.

## Milestone QA: a parent has no pull request

A parent's work is in its children, and a parent never has a pull request of its own, so
there is no head to review. The result of milestone QA is one comment on the parent record,
in the form of a QA review with one more line at the end:

```text
QA: <runtime>
Head: <40-character SHA of the integration branch commit the build ran from>
Build: <preview or staging URL, or "local on <computer>", and how it was started>

Criteria
1. <passed | failed | not QA's (test or inspection only)>: <what was tried and seen>

Smoke list
- <feature row>: <passed | failed>

Exploration
- <what was tried>: <what was seen>

Result: <passed | failed>
```

- `Head:` is the identity of the tested build. The comment names the merge commit of each
  child it covers, or says that `Head:` is at or after the last of them.
- **Passed**: every criterion and every smoke row that was run is marked passed. The
  Planner's closing report names this comment and its `Head:` in its evidence. A parent
  labelled `qa:required` is not closed before there is one.
- **Failed**: a `Findings` list as in a QA review. The Planner files each finding as a new
  sub-issue of the parent, usually `kind:bug`, and the parent reads Implement again. After
  those sub-issues close, a new pass runs on the new commit and is a new comment; the
  failed comment is never edited into a pass.
- Nothing in GitHub reads this comment or stops the parent from closing without it. It is
  trust only: the closing report, and the Reviewer's check of a `review:required` parent,
  are where a missing pass shows.

A worked example, on the parent #300 of the table above, after #301 to #303 merged:

```text
QA: Codex cloud
Head: 4f2a9c1e7b3d5a6088c1d2e3f4a5b6c7d8e9f0a1
Build: local on the owner's workstation, `main` at Head, started as the README says
Covers: #301 (merged as 9d1c0aa), #302 (merged as 77be412), #303 (merged as 4f2a9c1)

Criteria
1. passed: saved a search with two filters, reloaded, and it was listed with both.
2. passed: opened the saved search from the list and got the same results as before.
3. failed: deleted a saved search; it left the list but came back after a reload.

Smoke list
- Search: passed
- Saved searches: failed

Exploration
- Saved an empty search: refused with a message, as expected.

Result: failed

Findings
1. Criterion 3: save a search, delete it, reload the page; expected it to stay gone; it is
   listed again.
```

The Planner files finding 1 as sub-issue #304 of #300, and #300 reads Implement. When #304
has merged, a second comment in the same form, with the new `Head:` and `Result: passed`,
is the pass the closing report names.

## Release QA

Release QA has no pull request to review. Its result is one comment in the same form (first
line `QA: <runtime>`, `Head:` the candidate's commit, every row of the smoke list) on the
record or the release issue the owner names. A failed row stops the tag: the fix lands
through its own record, and the next candidate gets a new pass.

## The changelog

A release tag carries the `kind:feature` records closed as completed since the previous
release tag, one line each: the feature, the record, the pull request. In GitHub's issue
search for the repository:

```text
is:issue is:closed reason:completed label:kind:feature closed:>=<date of the previous release tag>
```

GitHub's generated release notes list the merged pull requests of the same range and are a
starting point; the records are the source. Writing the release is the owner's step.
