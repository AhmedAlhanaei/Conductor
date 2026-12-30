# ADR 0013: A scheduled check starts the thread of a Ready record that is free to start

- Status: Accepted, in force for `AhmedAlhanaei/Conductor` from the merge of the pull request
  of #183 that sets it `live`; not in force for the other three repositories (#160). Accepted
  by the owner's "yes to all.", 2026-11-28 16:45 UTC in the claude.ai project chat, to the
  eight decisions of #157 round 1 as the Planner listed them there at 16:43 UTC; "ready 157"
  at 16:47 UTC; both recorded in comments on #157
- Amended by: the section "Live on Conductor (#183)" below, which changes no decision; the
  section "The check thread (#212)" below, which changes decision 1 in one point: the
  scheduled task fires into one standing project thread, not into the project coordinator;
  the section "Start on Ready in a `manual` repository the owner names (#214)" below, which
  changes decision 5 in one point: a `manual` repository that the instruction file marks
  `starts on Ready` is started and assigned like an `auto` one
- Date: 2026-11-28
- Deciders: repository owner
- Task record: #158 (slice 1 of #157, the top-level record)
- Amends: ADR 0005, in one point: in `auto` the go-ahead to start a thread is the Ready on
  any leaf record, the owner's Ready on a top-level or owner-only record included, not only
  the Planner's Ready on a sub-issue. ADR 0011, in one point: the Planner's move from Ready
  to Implement may be prompted by this check instead of the owner's message; who moves the
  state does not change
- Roles: decisions grilled by the Planner (project thread "Auto-start threads for Ready
  issues"); this record written by the Implementer (a project thread)

## Context

In `auto` a readied record is already the go-ahead to start its thread, but nothing starts
it. The Planner is the claude.ai project coordinator, and it wakes when the owner writes in
the project chat, not when a label changes on GitHub. A Ready record therefore waits until
the owner asks for it by hand.

The page allowed a scheduled check only as a read-only reminder: "not authority to start,
reassign or publish". Starting a thread and assigning its record is exactly what that
sentence forbids, so the rule needs a decision and one named exception.

Facts the Planner looked up on 2026-11-28, recorded on #157:

- A claude.ai scheduled task can fire into the project coordinator's session, and only the
  coordinator can start a project thread. The shortest interval is one hour. It spends
  Claude usage and no GitHub Actions minutes.
- No route is known by which a GitHub Action starts a claude.ai project thread: `unknown`
  beyond that. A workflow on label events would also bill at least one minute per event in a
  private repository.
- One issue search per repository answers most of the question; the rest needs a read of
  each hit.
- Every claude.ai session writes to GitHub as the owner's login, so GitHub cannot tell which
  session, or the owner, applied `status:ready`.
- No tool available to a claude.ai session sets GitHub's native "Blocked by" relationship.
  The owner sets it in the issue sidebar, or a session on the owner's computer does.

## Decision

The eight decisions of #157 round 1, each accepted by the owner's "yes to all.":

1. **Mechanism.** One claude.ai scheduled task fires into the project coordinator. No GitHub
   Action, no webhook, no new App or token.
2. **Interval.** Every hour.
3. **Whose Ready counts.** The owner's Ready on a top-level leaf or an owner-only record is
   also the go-ahead to start it automatically. That label exists only on the owner's own
   "ready N", so the check adds no decision of its own.
4. **One check.** One check in the Conductor claude.ai project covers four repositories:
   `AhmedAlhanaei/Conductor`, `AhmedAlhanaei/gachabot`, `AhmedAlhanaei/Media-Studio` and
   `AhmedAlhanaei/murbeh`, with at most two threads at work in total.
5. **Other modes.** In a repository whose approval mode is `manual` or `unknown`, the check
   proposes the thread to the owner and waits.
6. **Native links first.** Before switch-on, the Planner lists for the owner the open Ready
   records whose dependency is written only in the body, and the native "Blocked by" links
   are set from that list.
7. **Rollout.** A dry run on Conductor, then live on Conductor, then the other three
   repositories one at a time, each after its own dry run.
8. **The record.** #157 is `P2`, `kind:feature`.

The rule those decisions add up to follows. The text the scheduled task carries is
[`docs/auto-start-check.md`](../auto-start-check.md); where that file and this record
differ, this record governs and the file is corrected through a pull request.

### Free to start

A record is free to start when all six hold:

1. It is an open issue labelled `status:ready`.
2. It has no assignee and no open pull request that closes it.
3. It does not carry `blocked:owner`.
4. No open issue blocks it under GitHub's native "Blocked by" relationship.
5. It is a leaf: it has no sub-issues, is not `kind:tracking` and is not the Backlog issue.
6. It carries no `agent:*` label naming an assistant other than the one the thread runs.

A dependency written only in prose is not read and holds nothing back. That is why decision
6 comes before switch-on, and why the page now tells the Planner to name the native link
when it files a record that must wait.

### Order

Highest priority first, oldest first within it, across all covered repositories together:
the page's Selection rule, with `kind:security` winning a tie.

### Limit

At most two threads at work in the project at a time, counted across all covered
repositories. A run starts at most one thread, and none while two are at work. A second
thread starts only after the page's conflict review: its record's allowed paths share
nothing with the running thread's, or it waits.

### What the check writes

One thing on GitHub: the assignment of the issue when its thread starts, which the page
already gives the Planner as the move from Ready to Implement and which takes the record
out of the next run's search. The check never applies or removes `status:ready`, never
changes a priority or any other label, never files, edits, closes or comments on a record,
never sets a dependency link and never merges. It starts no Reviewer thread.

The thread it starts is an ordinary Implementer thread: Task start still applies there, the
refusal of a record whose `status:ready` is not the owner's included.

### Report-only

Each covered repository has one of three settings in the instruction file: `off` (not
searched), `report-only` or `live`. In `report-only` a run reads everything, starts nothing,
assigns nothing and reports every Ready record with the verdict "would start" or the first
condition that holds it back. A change of setting is a pull request to the instruction
file, so the rollout of decision 7 is a series of small pull requests under #159 and #160.

### A `manual` or `unknown`-mode repository

The mode is read from the "Approval mode" line of the repository's `AGENTS.md` on its
default branch; anything that does not say `auto` is `manual` or `unknown`. There the check
starts nothing and assigns nothing: it proposes the thread to the owner in the project chat,
once per record, and the owner's answer starts it. Nothing is started or proposed in a
repository whose page says the project is Parked or Closed.

### Switching it off

One step: the scheduled task is paused. The owner pauses it in claude.ai, or writes "pause
auto-start" in the project chat and the Planner pauses it. A paused task does not fire, so
nothing starts. Where claude.ai lists scheduled tasks: `unknown` to this record; #159 names
it when the task exists. Threads already started are not stopped by the pause.

## Dry run on Conductor (#159)

Four runs by hand of the instruction text, Conductor `report-only`, nothing started and
nothing assigned. Demo issues #162 (blocker) and #163 (blocked by #162, native link set by
the owner in the issue sidebar) were filed under #157 and are closed as not planned.

| Run (UTC) | By | What it showed |
| --- | --- | --- |
| 2026-11-28 17:31 | Planner thread | #163 "blocked by an open issue"; #159 "assigned"; #146, #157 "parent"; #136 "agent label"; three free records "waits, two threads at work" |
| 2026-11-28 21:53 | Implementer of #159 | #162 closed: #163 "would start", nothing else changed on it; #169, #171 "open pull request" |
| 2026-12-05 20:05 | Implementer of #159 | #163 with `blocked:owner`: held back, "`blocked:owner`" |
| 2026-12-05 20:06 | Implementer of #159 | #163 with `kind:tracking` and no block: held back, "tracking" |

Every condition of "Free to start" has therefore been the reason on a record in a report.
The two-thread limit appeared once as a verdict; a run under the count as now written, and
the switch-off step, are `not shown`: both need the scheduled task.

What the dry run changed in the instruction text:

- The issue search ignores `-is:blocked`, without an error, unless the request carries
  `advanced_search=true`; the first reading returned the blocked #163 as free. The text now
  names the parameter, and a search that ignores the qualifier is a stop condition.
- A `report-only` run also runs the wider Ready search, since the first search drops the
  assigned, `blocked:owner` and blocked records it has to report.
- A free record behind the candidate has a verdict, "waits, behind #n".
- Threads at work are counted from GitHub: Ready records with an assignee and no open pull
  request that closes them. A run cannot tell an Implementer thread from a Planner or
  Reviewer thread, and the first run counted four. This makes the assignment at thread
  start load-bearing: #137 was started without one and read as free.

The first reading by the merged text would have started #136, a Codex demonstration without
an `agent:codex` label, and read #147 as free while it waited on an owner step written only
in prose. Both were corrected on the records (label, then the owner's step), not in the rule.

By the owner's "Yes" of 2026-12-05 20:05 UTC, #159 ends here, with Conductor still
`report-only`; the switch to `live`, the scheduled task and its live evidence are a further
sub-issue of #157.

## Live on Conductor (#183)

The owner's message of 2026-12-25 09:09 UTC, relayed into the claude.ai project "Conductor":
"I want claude to pick ready issues automatically". The Implementer of #183 read it as the
go-ahead for the switch the report-only runs were waiting for. No decision above changes:
the six conditions of "Free to start", the order, the limit of two threads at work and the
one write stay as they are.

The scheduled task, read from its listing on 2026-12-25 09:15 UTC:

| Fact | Value |
| --- | --- |
| Name | "Auto-start check" |
| Created | 2026-12-20 02:25 UTC, by a project thread on the owner's request |
| Schedule | minute 25 of every hour |
| Fires into | the project coordinator's session (shown: the listing names that session as the target, and the coordinator relays the reports) |
| Prompt | equal to the "Instruction text" section on `main` at `109cfdb`, read side by side by the Implementer of #183. The runs themselves only spot-checked section 0 (the file fetched, key lines found), not word for word |
| Last run before this record | 2026-12-25 08:25 UTC, delivered |
| Can be paused | `not shown`: the task has an enabled state, and no pause has been tried; criterion 7 of #183 |

Report-only runs fired by the task, 2026-12-20 to 2026-12-25: nothing started, nothing
assigned. The last report, from the run of 2026-12-25 07:25 UTC, as the coordinator gave
it: #183 would start; #210 and #208 held back by their open pull requests #211 and #209;
#178, #167, #157 and #146 parents; #136 agent label; #164 "could not be read". The run of
08:25 UTC was silent, nothing having changed. A hand reading of the same issues at 09:20
UTC agrees on every record but #164, which it could read:

| Record | Verdict |
| --- | --- |
| #210 | open pull request #211 |
| #208 | open pull request #209 |
| #183 | would start |
| #164 | waits, behind #183 |
| #178, #167, #157, #146 | parent |
| #136 | agent label |

Threads at work by the count of section 4: none. #208 and #210 were worked by threads that
did not assign their record, the gap #159 already named; both have an open pull request, so
neither is counted or started twice.

Two limits of the coordinator's session showed in those runs, and criterion 2 of #183 is
met only with them named:

- It reads GitHub without a credential. On this public repository the per-issue reads ran
  into the rate limit, so a record was reported "could not be read" and held-back reasons
  were carried over from the report before. A record that cannot be read is held back, so
  the failure starts nothing. A private repository cannot be read this way at all, which
  #160 has to solve before any of the other three is switched on.
- It cannot write to GitHub, so it cannot make the one write the check has. The correction
  this forces in the instruction text: where the Planner's session cannot write, it asks the
  thread it started to assign the issue to the owner's login for it, reads the assignee
  back on the next run, and does not start that record again; an unassigned started record
  is a stop condition. The assignment stays the Planner's move, delegated as the page allows
  for a bounded piece; #183 itself was assigned this way on 2026-12-25.

What the switch changes besides that correction: one cell of the table in the instruction file, `report-only` to
`live`, and the Status paragraph above it. After the merge the Planner replaces the task's
prompt with the merged text; until then section 0 fails on each run, which starts nothing
and tells the owner.

Still `not shown` when this section was written, since each needs the switch merged: the
first record started without a message from the owner, a quiet run, a run with two threads
at work, and the pause. Their evidence is added here when it exists.

## The check thread (#212)

The owner's message of 2026-12-30 06:39 UTC, spoken on a voice call in another claude.ai
chat and relayed into the claude.ai project "Conductor": "Okay, for 212, go ahead with the.
I will check using one standing thread." It answered the question the Implementer of #212
had put to the owner earlier the same morning with three candidates: (a) the scheduled task
fires into a standing project thread that has GitHub access, does the reading, and asks the
coordinator to start the thread; (b) the coordinator starts a short reading thread on each
run; (c) the coordinator's session is given GitHub access. The Planner and the Implementer
read the message as (a). The words were transcribed from speech.

What this changes in decision 1: "One claude.ai scheduled task fires into the project
coordinator" becomes "one claude.ai scheduled task fires into the check thread, one standing
thread of the project". The rest of decision 1 stands: no GitHub Action, no webhook, no new
App or token. "Free to start", the order, the limit of two threads at work and the one
write do not change. The correction of #183, by which the started thread assigned its own
issue, is replaced: the check thread assigns and reads the assignee back in the same run.

How the work is divided:

| Step | Who | Why |
| --- | --- | --- |
| Section 0, the searches, the reads, the order and the count | the check thread | it has the project's GitHub access; the coordinator's session reads without a credential |
| Starting the Implementer thread, proposing one in a `manual` repository, posting a report in the project chat | the project coordinator (the Planner), on one message from the check thread | only the coordinator can start a thread or post in the project chat |
| The assignment of the issue | the check thread, for the Planner | the Planner's move from Ready to Implement, delegated as the page allows for a bounded piece; the coordinator cannot write to GitHub |

The check thread holds no role of its own and decides nothing the text does not state. A
quiet run sends no message, so the coordinator is no longer woken every hour.

What the Implementer of #212 showed from a project thread on 2026-12-30, from 06:36
UTC, by hand and not by a fired run:

| Step | Result |
| --- | --- |
| Section 0 | the file on `main` fetched through the API and compared byte for byte with a checkout: equal. The task's stored prompt is readable from a thread through the task listing |
| Searches and reads on this repository | both searches answered with `advanced_search=true`; all nine Ready records read, none "could not be read" |
| A private covered repository | each of the three answered both searches (counts only: 6 of 7, 1 of 1 and 0 of 2 Ready records). All three stay `off`; the first `report-only` setting is #160's |
| The assignment | made on #212 by the thread at 06:36 UTC and read back |
| Rate limit | 5,000 requests an hour with the thread's access, 36 used by the whole reading |

The other two routes: (b) was not run; it costs a coordinator turn and a new thread every
hour, so a quiet run would not be silent. (c): no setting that gives the coordinator's
session GitHub access is known, `unknown` beyond that.

Cost of a run in Claude usage: one turn of the check thread, about ten GitHub requests
while only this repository is searched, and nothing else on a quiet run. No tool available
to a thread reports the tokens of a run, so the figure is `unknown`; it is less than before
#212 by the coordinator's hourly turn. GitHub Actions minutes: zero.

Limits that come with the route:

- The check thread is one place of failure. If it is resolved, archived or loses its GitHub
  access, the task fires into nothing or every read fails; a read that fails holds its
  record back, so the failure starts nothing. The task listing shows a failed delivery.
- A thread's GitHub access is fixed when it starts. A repository added to the check later
  needs a check thread started after the project had it.
- The check thread asks and assigns in one run without waiting for the coordinator. If the
  coordinator does not start the thread, the record is assigned with nobody working it; the
  text makes the coordinator's refusal a stop condition, and a silent miss shows only as an
  assigned record without a pull request.
- Like every limit of this check, the division of work is trust only.

After the merge, in this order: the Planner names the check thread (a standing thread of the
project that has all four repositories), the scheduled task is pointed at it with the
merged text as its prompt, and the first fired run is compared with a hand reading. Until
then the task fires into the coordinator with the earlier text, section 0 fails and nothing
starts.

Still `not shown` when this section was written, since each needs the task pointed at the
check thread: a fired run that reads every Ready record and passes section 0 word for word,
a fired run on a private repository in `report-only`, an assignment made by the check
thread on a record it asked for and seen in the next run's search, and a quiet run that
wakes nobody. Their evidence is added here when it exists.

## Start on Ready in a `manual` repository the owner names (#214)

The owner's message of 2026-12-30 06:36 UTC, spoken on a voice call in another claude.ai
chat and relayed into the claude.ai project "Conductor": "So start ready issues by
themselves in Morbeh". The words were transcribed from speech; the Planner and the
Implementer read "Morbeh" as `AhmedAlhanaei/murbeh`. The record #214 states the other half
as the owner's: every merge there stays his.

What this changes in decision 5: "In a repository whose approval mode is `manual` or
`unknown`, the check proposes the thread to the owner and waits" gains one exception. A
`manual` repository that `docs/auto-start-check.md` marks `starts on Ready` is treated in
section 5 of the instruction text like an `auto` one, for starting and assigning only: the
check thread asks the coordinator for the Implementer thread and assigns the issue, with no
proposal. The section "A `manual` or `unknown`-mode repository" above still holds for every
repository that is not marked, and for a marked one whose approval mode line is missing or
says anything but `manual`.

Why it adds no decision: in `manual` every gate is the owner's, so every `status:ready`
there is the owner's own Ready on that record. The proposal asked for a second go-ahead on
a record the owner had already readied.

What it does not change:

- The Merge gate. A marked repository stays `manual`: its approval mode, its variables and
  its required checks are untouched, the started thread stops at the Merge gate and arms no
  auto-merge, and the check's message to the coordinator says so.
- "Free to start", the order, the limit of two threads at work in total, and the one write.
  Sections 2 to 4 and 7 of the instruction text are the same as before #214.
- Task start in the started thread. It still refuses a record without `status:ready`, a
  record meant for another assistant, and one already worked elsewhere.
- The other repositories. Only `AhmedAlhanaei/murbeh` is marked. `AhmedAlhanaei/Media-Studio`
  and `AhmedAlhanaei/gachabot` are not: the owner has not named them, and a mark is added
  only by a pull request on the owner's own message naming the repository.

No effect yet: murbeh's setting stays `off`. It moves to `report-only` and then `live`
under #160, after its dry run. The sentence of murbeh's own page by which the Planner
proposes the thread in `manual` is changed by a record of that repository, not here.

Limits:

- That a Ready in a `manual` repository is the owner's is trust only. Sessions write
  through the owner's login, so the issue timeline cannot tell a label the owner applied
  from one a session applied on his message; the Ready comment names the message.
- The mark is one cell of a file. Nothing in GitHub stops a pull request that marks another
  repository; the review of that pull request and the owner's merge are where it shows.

Still `not shown` when this section was written: the scheduled task carrying this text and
passing section 0 on a fired run (the task is not yet pointed at the check thread, as the
section above says), and a thread started in murbeh without a proposal (#160). Their
evidence is added here when it exists.

## Not decided here

- The scheduled task itself, its name and its first run: #159.
- How the native "Blocked by" link is set without the owner's click: no route is known from
  a claude.ai session; #159 carries it.
- The approval mode and labels of gachabot, Media-Studio and murbeh: `unknown` until each
  one's dry run under #160.
- A scheduled Reviewer: Backlog line L15, not part of this.

## Consequences

- A record readied in a `live`, `auto`-mode repository is in Implement within about an hour
  with no message from the owner, when fewer than two threads are at work.
- A Ready label is now enough to start work. A record that should wait must say so in a form
  GitHub can be searched for: `blocked:owner`, a native "Blocked by" link, or no
  `status:ready` yet. Keeping a later slice in Triage until its predecessor merges, as #159
  and #160 are kept, stays valid.
- The limits of the check are trust only. Nothing in GitHub stops a run that breaks them;
  the assignment in the issue timeline, the thread and the weekly backlog review are where
  it shows.
- GitHub Actions minutes spent by the check: zero. It adds no workflow.
- The check depends on the coordinator being reachable by a scheduled task. If the task
  cannot fire or cannot be paused, that is a stop condition of #157, not something to work
  around.
