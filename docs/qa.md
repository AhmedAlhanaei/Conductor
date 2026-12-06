# QA

Reference for the QA step of [ADR 0015](adr/0015-qa-and-feature-list.md). The page and the
ADR govern; this file is the detail they point to. QA tries the running build the way a user
would. It reads no diff: that is the Reviewer's work.

## Which records

- A record labelled `qa:required`, in any repository.
- Every `kind:feature` record in an application repository. The Planner applies
  `qa:required` to it when filing, so the label is the one fact to look for.
- The owner may add or remove the label on any record.
- Conductor's own records: none.

Until `linked-task` reads the label (#180), nothing in GitHub holds a pull request back for
QA. The rule is trust only until then.

## When

- **Task QA**: on the open pull request, on its current head, before merge. A push makes a
  new head, and a new head needs a new pass.
- **Release QA**: on the release candidate, after the owner decided to release and before
  the release tag (ADR 0012).
- There is no sprint QA. A sprint that ends with a release candidate gets release QA.

## Who

A thread on a runtime other than the one the pull request names as the Implementer's. It
never pushes to the branch, never fixes a failure itself, never edits the pull request and
never merges. It may be the same thread as the Reviewer only when it submits two separate
reviews, one for each job.

## Where the build runs

1. A preview or staging deploy of the head, where the repository has one. Starting a deploy
   is the owner's step unless the repository's own page says otherwise.
2. Otherwise a local run of the head, started by the commands in the repository's README,
   on the owner's local machine. A thread reaches that computer only with the owner's
   approval; without it, the owner starts the build and the thread works against it.

Stop and ask the owner when a pass needs a deploy, a credential, spending or live input
(anything that acts on a real account or a real customer). Say in the review where the build
ran and at which commit; a pass against any other commit than the head is not a pass of that
head.

## The three parts of a pass

1. **The record's acceptance criteria.** Try each numbered criterion by hand in the running
   build. A criterion that names only a test or an inspection of a file is not QA's: say so
   and leave it to the Reviewer.
2. **The smoke list.** The rows of the repository's `docs/features.md`, on the build under
   test: the file is kept short enough to run whole. Follow the smoke steps as written; a
   step that can no longer be followed is a finding against the row. A repository without
   the file has no smoke list yet: say so in the review.
3. **Exploration.** A few minutes around what changed: the neighbouring screens, an empty
   input, a repeat, a back and a reload. Report what was tried, not only what failed.

After a pass, the "Last QA pass" date of each row that was run belongs in
`docs/features.md`. QA does not push: for task QA the review names the rows and the
Implementer's next push, or the next feature pull request, carries the dates; for release
QA the owner or a record's pull request writes them.

## The QA review

One native GitHub review of the head commit. The first line is exact:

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
