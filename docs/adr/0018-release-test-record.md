# ADR 0018: The release test covers the review path, names its own record and is closed unmerged

- Status: Proposed. Not accepted: the owner has not accepted this record, and the merge of
  the pull request that adds this file does not accept it. Three of its choices were accepted
  by the user through Skydive on 2026-12-19 (a request of 16:36 UTC, recorded in #197):
  the conditional review-path checklist item, a per-release release-test record in the
  adopter, and closing the test pull request unmerged. That acceptance covers those three
  choices and not this record's wording. Everything under "Proposed wording" is the
  Implementer's proposal. Until the owner accepts this record, ADR 0012 governs as written
- Date: 2026-12-19
- Deciders: repository owner
- Task record: #197
- Amends, once accepted: ADR 0012, in four points: a fourth checklist item for the review
  path; the record the test pull request names and that the pull request is closed
  unmerged; the promotion commands; the commit of the first release
- Roles: findings by a Reviewer (a same-runtime Claude advisory review of pull request 154,
  not an independent one); this record written by the Implementer (a project thread)

## Context

ADR 0012 has one adopter test a release candidate on one pull request before `v1` moves.
An advisory review of the pull request that added it, and the first release itself, left
four points open.

1. The checklist has three items: the check's name, the failure with no task named, and a
   plain pass. None exercises the review path: the `pull_request_review` trigger in the
   caller and the re-run of the `pull_request` run, which needs `actions: write` in the
   caller. A caller without that permission passes all three items and still leaves a
   review unable to unblock a merge.
2. Item 3 needs a Ready task for the test pull request to close. ADR 0012 does not say
   which record that is. Its decision 5 says the adopter's caller "returns to `v1` before
   its pull request merges", so the pull request merges with an empty diff from the second
   release on, and closes a record with no change behind it.
3. The promotion commands retype `SHA`. "The same commit" is then something the owner
   copies, not something the command guarantees.
4. Its last paragraph says the first release is on `79613a7`. The tags `v1-rc1`, `v1.0.0`
   and `v1` are on `3d27c9b1062628487fe25cc5356f207229833cd0` (read from this repository's
   tags on 2026-12-19).

What happened on the first release is reported in a
[comment on #152](https://github.com/AhmedAlhanaei/Conductor/issues/152#issuecomment-7242739607):
the candidate's test pull request passed item 3 through the review path and was closed
unmerged, and the comment reports the owner's choice of `3d27c9b` over `79613a7`. A session
wrote that comment, so it is evidence of those events and of that choice, not the owner's
own words.

## Decision

Items 1 to 3 carry the three accepted choices. Items 4 and 5 are factual proposals. None of
the five is in force before the owner accepts this record.

1. The checklist gains a fourth item, run when the release touches the review path and
   skipped, with the reason written in the test's result, when it does not (accepted
   choice):

   4. On a task that requires a review, the check fails on the head until a review is
      submitted; after a native review of the head that does not request changes, the check
      passes on that head with no push and no edit of the pull request.

2. The test pull request names a release-test record in the adopter, one record per release
   candidate (accepted choice). A candidate that fails gets no second test on the same
   record: the next candidate has its own.
3. The test pull request is closed unmerged. It is never merged and never armed for
   auto-merge (accepted choice). This replaces the last sentence of ADR 0012's decision 5
   ("The adopter's caller returns to `v1` before its pull request merges") and the line
   "Two pushes at most: the candidate ref, then `v1` after the promotion": the test needs
   one push, the candidate ref, and the adopter's default branch never leaves `v1`.
4. The promotion reads the commit from the candidate tag instead of a retyped SHA:

   ```sh
   git fetch origin --tags
   git tag v1.0.0 'v1-rc1^{commit}'
   git tag -f v1 'v1-rc1^{commit}'
   git push origin v1.0.0
   git push --force origin refs/tags/v1
   ```

   `v1-rc1` and `v1.0.0` stand for the candidate that passed and its exact tag. The
   candidate command of ADR 0012 still takes the `SHA` of the `main` commit to release:
   that is where the commit is chosen. `'TAG^{commit}'` resolves a lightweight or an
   annotated tag to its commit, as the rollback command of ADR 0012 already does.
5. The first release, `v1-rc1`, then `v1.0.0` and `v1`, is on
   `3d27c9b1062628487fe25cc5356f207229833cd0`, not on `79613a7`, the commit ADR 0012's last
   paragraph names.

## Proposed wording

The accepted choices do not say how the release-test record works. The following is the
Implementer's proposal for it, for the owner to accept, change or strike.

- What the record is. An ordinary record of the adopter, filed with its form: one priority,
  one category (`kind:chore` proposed), the candidate tag in its title, and the checklist
  as its acceptance criteria. It is filed when the candidate is cut.
- How it satisfies `linked-task`. The test pull request's body names it with a closing
  keyword in item 3, so the check reads it as the one open, Ready task the pull request
  closes. It therefore needs `status:ready` under the adopter's own gates before the test,
  like any record. When item 4 runs, the record is one that requires a review: it carries
  the adopter's review-required label for the test. `blocked:owner` cannot be used to hold
  it, because the check refuses a pull request that closes a record carrying it.
- What happens after the unmerged close. No merge closes the record. Its result is one
  comment on it: the candidate tag and its commit, one row per checklist item with its
  evidence, and passed or failed. The record is then closed as completed when the test
  ran to an end, whether the candidate passed or failed, because the work of the record
  is the test; the comment carries the outcome. A test that could not run is closed as
  not planned with the reason.
- Who readies and who closes it follows the adopter's own page and is not decided here.

## Open for the owner

1. `qa:required`. Under ADR 0017 the Planner labels every top-level record of an
   application repository, and `linked-task` holds a pull request that closes a labelled
   record until its head has a QA review. A release-test record filed top-level would be
   labelled by that rule, and item 3 would then not pass on a plain Ready task. Proposed:
   the release-test record does not carry `qa:required`, as an explicit exception the owner
   gives; the alternative is to file it as a sub-issue, which the rule does not label. Not
   decided here.
2. A Ready record that is never meant to be implemented. Where the auto-start check
   (ADR 0013) is live in the adopter, a Ready, unassigned leaf record is one it may start a
   thread for. Proposed: the release-test record is assigned when it is readied, so the
   check reads it as taken. Not decided here.
3. A test review. On the first release the review of item 3 came from the Implementer's
   own runtime, on the owner's choice, and said so in its text. Whether item 4 accepts
   such a test review or needs a Reviewer on another runtime is not decided here.
4. Whether "the release touches the review path" is judged by the owner, by the pull
   requests' paths since the previous release, or always run. Proposed: the owner judges it
   when cutting the candidate, and the result says which.

## Not changed

- The decisions of ADR 0012 other than the last sentence of its decision 5: `main` as the
  staging line, a tag or a SHA in the caller, candidates `v1-rcN`, exact tags, the rollback,
  no staging branch, and that tags are the owner's step.
- The candidate and rollback commands of ADR 0012.
- The release QA of ADR 0015.
- No tag is created, moved or deleted by this record, and no tag ruleset is decided: that
  is an owner setting, open.
- No test pull request has been created or closed, and no release performed, under #197.

## Consequences, once accepted

- Every release leaves one closed record in the adopter with its checklist result, and one
  closed, unmerged pull request.
- A release that touches the review path is tried through it before `v1` moves.
- The adopter's default branch never carries a candidate ref.
- The owner files, readies and closes one more record per candidate in the adopter, or has
  the adopter's Planner do so where its page allows.
