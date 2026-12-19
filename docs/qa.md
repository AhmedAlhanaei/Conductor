# QA

Reference for the QA step of [ADR 0015](adr/0015-qa-and-feature-list.md), as
[ADR 0017](adr/0017-milestone-qa.md) amends it. The page and the ADRs govern; this file is
the detail they point to. QA tries the running build the way a user
would. It reads no diff: that is the Reviewer's work.

## Which records

A record labelled `qa:required`, in any repository. The label is the one fact to look for.

- **By rule**: every top-level record of an application repository, whatever its kind:
  `kind:feature`, `kind:bug`, `kind:chore`, `kind:ops`, `kind:security` and a
  `kind:tracking` parent alike. The Planner applies the label when filing, or at Ready on a
  record somebody else filed, and to no task or sub-issue: QA is for the top-level record.
- **QA is needed to close it.** A top-level record labelled `qa:required` is not closed as
  completed before a passing QA result is recorded on it.
- **By exception**: any record the owner labels, a sub-issue included. The owner may also
  remove the label from any record.
- Conductor's own records: none.
- A label that a record already carried before ADR 0017 stays until the owner removes it.

Review and verification are separate and unchanged: every pull request runs the
verification contract and gets the review its record requires, labelled for QA or not.

A parent and its sub-issues, as the Planner files them in an application repository:

| Record | Labels the Planner applies | QA |
| --- | --- | --- |
| #300 Saved searches (top-level, will be split) | `P2`, `kind:feature`, `qa:required` | one pass after #301 to #303 are closed, recorded as a comment on #300; #300 closes after it passes |
| #301 Save a search (sub-issue of #300) | `P2`, `kind:feature` | none; its pull request needs `verify` and any required review |
| #302 List and open saved searches (sub-issue) | `P2`, `kind:feature` | none |
| #303 Delete a saved search (sub-issue) | `P2`, `kind:feature`, and `qa:required` added by the owner | task QA on its pull request before merge, by exception; `linked-task` holds it |
| #310 Export as CSV (top-level, small) | `P2`, `kind:feature`, `qa:required` | one pass after #311 is closed, recorded as a comment on #310 |
| #311 Export as CSV: the change (the one sub-issue of #310) | `P2`, `kind:feature` | none |
| #320 Move the test suite to the new runner (top-level) | `P2`, `kind:chore`, `qa:required` | one pass after #321 is closed: see "Work with nothing new to run" |
| #321 Move the test suite: the change (the one sub-issue of #320) | `P2`, `kind:chore` | none |

## When

- **Milestone QA**: on a labelled top-level record, once, after its last sub-issue closes
  and it reads Review, and before it is closed. Task-level QA is deferred to this pass. It
  runs on the build the repository uses for QA, at a commit that contains every child's
  merge: where the repository has a staging deploy, on staging after the owner deployed
  that commit; where it has none, on a local run of the integration branch. No repository
  is assumed to have staging. The order is: the sub-issues' pull requests merge, each with
  its own verification and review; the build is deployed where there is a staging deploy;
  QA runs; the result is recorded on the top-level record; the record closes on a pass.
- **A top-level record keeps its work in sub-issues**, a small one in a single sub-issue,
  as the page already says of a parent's own work. Its pull requests then close sub-issues,
  the record stays open through the merge and any deploy, and QA can run afterwards.
- **Task QA**: on a labelled record that its own pull request closes (a sub-issue the owner
  labelled, or a labelled top-level record that was not given a sub-issue): on the open
  pull request, on its current head, before merge, so it needs a build of that head. A push
  makes a new head, and a new head needs a new pass.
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

1. A preview or staging deploy, where the repository has one: of the head for task QA, of
   a commit that contains every child's merge for milestone QA. Starting a deploy is the
   owner's step unless the repository's own page says otherwise; QA never deploys.
2. Otherwise a local run of the same commit, started by the commands in the repository's
   README, on the owner's local machine. A thread reaches that computer only with the
   owner's approval; without it, the owner starts the build and the thread works against it.

Stop and ask the owner when a pass needs a deploy, a credential, spending or live input
(anything that acts on a real account or a real customer). Say in the review where the build
ran and at which commit; a pass against any other commit than the head is not a pass of that
head. For milestone QA the commit is the one the tested build was made from, on the
integration branch and containing every child's merge. A staging deploy that shows an
earlier commit is not the milestone's build: stop and ask the owner for the deploy.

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

## Work with nothing new to run

A top-level record of any kind is in scope, so some passes are for work a user cannot see:
a chore, a change to the build or to operations, a hardening, a tracking parent of such
work. QA still tries a running build and reads no diff. For such a record:

1. **Criteria.** Try each criterion that can be observed in something that runs: the build
   starts as the README says, the job or script the record changed runs and gives the
   stated result, the setting takes effect, the request that should now be refused is
   refused. A criterion that names only a test or an inspection of a file is marked
   `not QA's (test or inspection only)`, with the place its evidence is: the `verify` run or
   the Reviewer's review of the sub-issue's pull request. QA does not repeat that evidence
   and does not count it as its own.
2. **The smoke list.** Run it whole on a build that contains the change. For this kind of
   work it is the main evidence: the product still does what it did.
3. **Exploration.** A few minutes around what the change could have disturbed.

The result is `passed` only when something was run and nothing failed: at least the smoke
list, or one criterion tried in the running build. Where nothing could be run, because every
criterion is a test or an inspection and the repository has no `docs/features.md`, the
comment says so and ends `Result: not run`. That is not a pass and it does not let the
record close: the owner decides, by removing the label from that record or by naming what
should be run. A pass that needs a deploy, a credential, spending or live input stops for
the owner, as everywhere; on a `kind:security` record QA tries only what the record's
criteria describe and probes nothing else.

## Milestone QA: a parent has no pull request

A parent's work is in its children, and a parent never has a pull request of its own, so
there is no head to review. The result of milestone QA is one comment on the top-level
record, in the form of a QA review with a `Covers:` line and a `Result:` line. `Result:` is
always the last line; on a failure the `Findings` list comes before it:

```text
QA: <runtime>
Head: <40-character SHA of the integration branch commit the build was made from>
Build: <staging URL after the owner's deploy of Head, or "local on <computer>", and how it was started>
Covers: <each sub-issue with its merge commit, or "every sub-issue; Head is at or after the last merge">

Criteria
1. <passed | failed | not QA's (test or inspection only)>: <what was tried and seen>

Smoke list
- <feature row>: <passed | failed>

Exploration
- <what was tried>: <what was seen>

Findings
1. <only on a failure: criterion number or feature row>: steps to reproduce; expected; seen.

Result: <passed | failed | not run>
```

- `Head:` and `Build:` are the identity of the tested build: which commit, and where it ran.
- **Passed**: every criterion and every smoke row that was run is marked passed, and there
  is no `Findings` list. The Planner's closing report names this comment and its `Head:`
  in its evidence. A top-level record labelled `qa:required` is not closed before there is
  one.
- **Failed**: the Planner files each finding as a new sub-issue of the record, usually
  `kind:bug`, and the record reads Implement again. After those sub-issues close, and after
  a new deploy where the build is on staging, a new pass runs on the new commit and is a
  new comment; the failed comment is never edited into a pass.
- **Not run**: nothing could be run (see "Work with nothing new to run"). It is not a pass;
  the record stays open for the owner's decision.
- Only the thread that ran the pass writes this comment. Nobody else records a pass, and a
  comment that reports no run of the build is not one.
- Nothing in GitHub reads this comment or stops the parent from closing without it. It is
  trust only: the closing report, and the Reviewer's check of a `review:required` parent,
  are where a missing pass shows.

A worked example, invented for this page, on the parent #300 of the table above, after
#301 to #303 merged. The repository in it has no staging deploy; with one, the `Build:`
line would name the staging URL and the owner's deploy of `Head`:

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

Findings
1. Criterion 3: save a search, delete it, reload the page; expected it to stay gone; it is
   listed again.

Result: failed
```

The Planner files finding 1 as sub-issue #304 of #300, and #300 reads Implement. When #304
has merged, a second run of the build at the new commit is recorded as a second comment in
the same form. Only if that one ends `Result: passed` does the closing report name it and
#300 close.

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
