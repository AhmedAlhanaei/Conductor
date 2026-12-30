# ADR 0019: TLA+ models for changes whose bugs are interleavings, checked in `verify`

- Status: Proposed. The owner readied #186, whose criteria name what this record states
  (when a record needs a model, the layout, the `_fails` convention, the pinned tool and
  the `review:required` rule), and answered three decisions on it (comment on #186,
  2026-12-16) and one on the tool version (2026-12-20, below). That covers those points and
  not this record's wording, which is the Implementer's. The merge of the pull request that
  adds this file does not accept it
- Date: 2026-12-20
- Deciders: repository owner
- Task record: #186
- Number: filed as ADR 0017 on 2026-12-15; renumbered 0019 on 2026-12-20 because ADR 0017
  (milestone QA) and ADR 0018 (release-test record) reached `main` first
- Amends: nothing. It adds one practice and one row to the verification contract. ADR 0011
  (states, native reviews), ADR 0010 (reusable workflows) and ADR 0012 (releases) stay as
  they are
- Amended by: #210 (2026-12-25), in decision 5 only: the jar is committed as
  `specs/tla2tools.jar` and `verify` no longer downloads it. The dated paragraphs below
  (decision 5, the owner's decisions, Limitations) carry the change; the earlier text stays
  as written
- Release: none. `pr-policy.yml` and what an adopter calls or copies are unchanged
- Roles: model and plan by a Claude session with the owner (thread "Plan how to use TLA+
  for our specs", 2026-12-15); this record written by the Implementer (a project thread)

## Context

`linked-task` is a protocol between actors that act at different times: two runs of the
check per head (`pull_request` and `pull_request_review`), the re-run between them (#142,
#155), pushes, reviews and the merge, which follows only the `pull_request` run. Its bugs
so far were interleavings, not single steps: two pull requests on one head (#89, #91), the
merge following the wrong run (#142), and the fail-open after an early exit that #164 found
by reading the code. The unit tests in `tests/test_pr_policy.py` check one run at a time.
Nothing checked the combinations.

A TLA+ model states the actors and what each may do, and the TLC model checker tries every
order of their steps within a bound. The first model, of the merge gate, was written on
2026-12-15 and is `specs/merge-gate/MergeGate.tla`.

## Decision

1. When a record needs a model. A record whose change has two writers of one fact, a queue,
   a lease, a retry or a re-run names a model in its acceptance criteria: a new one, or a
   change to an existing one. Any other record needs none. The Planner says so when filing;
   the owner's Ready settles it.
2. Where models live. `specs/<area>/` holds one TLA+ module and its configs, named
   `MC_<what>.cfg`. The module's header names the records and decisions it models and says
   what is out of scope.
3. The `_fails` convention. A config whose name ends in `_fails` is an expected violation:
   a known bug, or a window the owner accepted. It carries a comment line
   `\* Violates: <Invariant>` and must report a violation of that invariant. Any other
   config must report none. An expected violation that stops failing is a failure of the
   check, so a fix has to rename or remove its config in the same pull request, and a
   weakened model cannot pass unseen.
4. How models are checked. `specs/check.sh` runs TLC on every `specs/**/MC_*.cfg`, prints
   one line per config and exits non-zero on any mismatch. `verify` runs it in its one job,
   after setting up Java 21 (Temurin), downloading the jar and checking its checksum. It is
   a row of the verification contract.
5. The pinned tool. `tla2tools.jar` from the `v1.8.0` release of tlaplus/tlaplus,
   `https://github.com/tlaplus/tlaplus/releases/download/v1.8.0/tla2tools.jar`, with the
   SHA-256 in `specs/tla2tools.sha256`:
   `b6cd3c359d6b9f5ee8af6699fb8e0e87606cbbff644954fbe79fd8f4b68da6f7`
   (4,515,105 bytes, two downloads on 2026-12-20 02:36 and 02:40 UTC; its manifest reads
   `Build-TimeStamp: 2026-12-16T02:21:33.585Z` and `X-Git-Revision:
   7c00e6c4f31e587b17fdd8a9a619ddd150d2bd6e`). `verify` and `specs/check.sh` both refuse a
   jar with another checksum.

   Since #210 (2026-12-25): the jar is committed as `specs/tla2tools.jar` and `verify`
   reads that file; nothing is downloaded. The committed jar is the one the `v1.8.0`
   address served on 2026-12-25, SHA-256
   `9b36e67cd0e1200c7c9cb7cb33ee3b23ace9df55d15e90a9a939f04a5a771ea1` (4,515,175 bytes,
   two downloads on 2026-12-25 06:30 and 06:31 UTC that agree; its manifest reads
   `Build-TimeStamp: 2026-12-24T20:11:34.242Z` and `X-Git-Revision:
   cc8aa015febd8504d74f19b475da489848af9de9`). `specs/tla2tools.sha256` holds that
   checksum, and `verify` and `specs/check.sh` still refuse a jar with another one, so a
   changed file in the repository is caught as a changed download was. Locally:
   `TLA_JAR=specs/tla2tools.jar specs/check.sh`. The jar carries its own licence files
   (`License.txt`, `META-INF/LICENSE.md` and those of the libraries it bundles).
6. Review. A pull request that removes or weakens an invariant, adds a constraint that
   hides a trace, or turns a passing config into a `_fails` one needs `review:required` on
   its record. No check enforces this; it is the Planner's when filing and the Reviewer's
   when reading.

## The owner's decisions

Recorded in a comment on #186 on 2026-12-16, each the recommended answer:

1. The merge-gate model goes first. A model of auto-start (ADR 0013) follows before #183
   switches Conductor to `live`.
2. The change #164 asks for waits until this model is on `main`. "`MC_fixed` holds" is then
   added to #164's acceptance criteria, as a separate step on the owner's word.
3. The window `MC_window_fails` shows is accepted, as #164's non-goal says. The config
   stays as a documented expected violation.

On 2026-12-20 the Implementer stopped on a stop condition of #186: the jar behind the
`v1.8.0` address no longer had the checksum the record carried from 2026-12-15
(`23fd7a13617b05a86f2ed3de0d86776968fa1f4096bbff2f5db98190728d091d`), and its manifest
showed a build of 2026-12-16. Three choices were put to the owner: pin `v1.7.4`, keep
`v1.8.0` with the checksum of the day, or commit the jar. The owner answered "Keep v1.8.0"
(02:39 UTC, passed to the project thread from another of the owner's chats; the handoff
comment on #186 carries the evidence).

On 2026-12-25 the address served another jar again and `verify` failed on every pull
request (first seen on pull request 209). #210 put the same three choices to the owner,
with "keep `v1.8.0` with the checksum of the day" as the default. The project coordinator
then told the owner in the project chat (06:28 UTC) that readying #210 would mean
committing the jar and would cover one download into the cloud workspace to make that copy
and run the models; `status:ready` was applied to #210 by the owner's login at 06:29 UTC.
That label after that message is the evidence for "commit the jar"; the owner's own words
naming the choice are not on record.

## What the merge-gate model shows

Read from `specs/check.sh` on 2026-12-20, TLA+ tools as pinned, Java 21:

| Config | Result | Distinct states |
| --- | --- | --- |
| `MC_fixed.cfg` | holds | 114 |
| `MC_bug164_fails.cfg` | violation of `NoGreenOverChangesAfterReviewRun` in 6 states | 88 when it stops |
| `MC_window_fails.cfg` | violation of `NoMergeOverChanges` in 6 states | 90 when it stops |

- `MC_bug164_fails`: a review approves, the `pull_request` run passes, a second review
  requests changes, its review run exits early, and the required check is still green on
  that head. This is today's behavior of `pr-policy.yml`, as #164 describes it.
- `MC_window_fails`: with the early exit re-running a green run, a merge can still land
  while the review run of a request for changes is in flight.
- The 114 states of `MC_fixed` equal the count observed on 2026-12-15 with the earlier
  build of the jar.

## Limitations

- The pin can break without a change here. Upstream replaced the jar behind the `v1.8.0`
  address at least once (between 2026-12-15 and 2026-12-16). How often it does is unknown:
  the release's metadata could not be read from the session that wrote this. When it
  happens again, the checksum step of `verify` fails on every pull request of this
  repository until `specs/tla2tools.sha256` is updated. That update is a change like any
  other: a record, a pull request, the new jar's models run and their verdicts and state
  counts compared with the table above. The owner chose this over a release whose jar does
  not change.
- Since #210 (2026-12-25) the point above no longer holds as written: the jar changed
  upstream again on or before 2026-12-25 (a build of 2026-12-24), and the jar is now
  committed, so upstream can no longer break `verify`. The cost moved: the repository
  carries a 4.5 MB binary, and the tool is updated only by a record that replaces the file
  and its checksum together and re-runs the models. The committed jar is a nightly build
  behind a release address, not a fixed release.
- A model checks the design it states, within its bound (`MaxPushes = 2`, one pull
  request, one reviewer), not the code of `pr-policy.yml`. Nothing ties the two together:
  a change to the checker that the model does not follow leaves the model green and wrong.
  Decision 6 and the Reviewer are the only guard.
- `MC_fixed` models a fix that is not in `pr-policy.yml`. Until #164 lands, "holds" is a
  statement about the proposed design, and `MC_bug164_fails` is the statement about `main`.
- Safety only. No config checks that a pull request can ever merge.
- `specs/check.sh` has no unit tests: `tests/` is outside #186's allowed paths. Its two
  failure directions were shown by hand in the pull request of #186.
- Adopters get nothing from this record: the reusable workflow and the template are
  unchanged, and a repository that copied `ci.yml` before this record has no model step.

## Not changed

- `pr-policy.yml` and `linked-task` in any way; #164 is not addressed here.
- The task form, the skills, the template and the README.
- No model of auto-start, the record states or the approval modes. Later records.

## Consequences

- `verify` downloads two things it did not before, a JDK and the jar, and runs three TLC
  checks of under a second each. The job stays one job on Linux with `timeout-minutes: 5`.
- A local run of the whole contract needs Java 21 and the jar.
- A change to the merge gate now has a place to state its interleavings before the code is
  written, and an expected violation that a fix must retire.
