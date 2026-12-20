"""Regression tests for the weekly report embedded in `.github/workflows/backlog-review.yml`.

The tests execute the workflow's own `run: |` script with `subprocess.run` replaced by a fake
that answers the `gh` calls the report makes, so no network is used. Run from the repository
root:

    python3 -m unittest discover -s tests -p 'test_*.py'
"""
import base64
import contextlib
import datetime
import io
import json
import os
import pathlib
import re
import subprocess
import tempfile
import textwrap
import unittest
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "backlog-review.yml"
NOW = datetime.datetime.now(datetime.timezone.utc)
HEAD = "a" * 40
OLD = "b" * 40

DEFAULT_ENV = {
    "GITHUB_REPOSITORY": "owner/repo",
    "PRIORITY_LABELS": "P0,P1,P2,P3",
    "BLOCKED_LABEL": "blocked:owner",
    "CATEGORY_PREFIX": "kind:",
    "TRACKING_LABEL": "kind:tracking",
    "READY_LABEL": "status:ready",
    "STALE_DAYS": "7",
    "REVIEW_ISSUE": "",
    "GITHUB_SERVER_URL": "https://github.com",
    "GITHUB_RUN_ID": "77",
}
RUN_LINK = "https://github.com/owner/repo/actions/runs/77"
SEARCH_LINK = "https://github.com/owner/repo/pulls?q=is%3Apr+is%3Amerged+merged%3A%3E%3D2026-11-28T18%3A17%3A00Z"
NOT_CLEARED = "not cleared"


def embedded_script():
    lines = WORKFLOW.read_text(encoding="utf-8").splitlines()
    for index, line in enumerate(lines):
        if line.strip() == "shell: python" and lines[index + 1].strip() == "run: |":
            indent = len(lines[index + 1]) - len(lines[index + 1].lstrip())
            body = []
            for next_line in lines[index + 2:]:
                if next_line.strip() and (len(next_line) - len(next_line.lstrip())) <= indent:
                    break
                body.append(next_line)
            return textwrap.dedent("\n".join(body)) + "\n"
    raise AssertionError("no `shell: python` step with a `run: |` block in backlog-review.yml")


def days_ago(days):
    return (NOW - datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")


def issue(number, *labels, title="A task"):
    return {"number": number, "title": title, "labels": [{"name": name} for name in labels], "assignees": [],
            "updatedAt": days_ago(0), "createdAt": days_ago(1)}


def review(login="grok-conductor", state="COMMENTED", commit=HEAD, body="", association=None, kind=None):
    """A review node as the GraphQL search returns it. By default `grok-conductor` is an app's
    bot with no association, `author` is the repository owner and anyone else a collaborator."""
    bot = login == "grok-conductor"
    if association is None:
        association = "NONE" if bot else "OWNER" if login == "author" else "COLLABORATOR"
    return {"state": state, "body": body, "authorAssociation": association,
            "author": {"login": login, "__typename": kind or ("Bot" if bot else "User")}, "commit": {"oid": commit}}


def pull(number, *reviews, merged=None, created=30, draft=False, title="A change", author="author", more_reviews=False):
    return {"number": number, "title": title, "url": f"https://github.com/owner/repo/pull/{number}",
            "createdAt": days_ago(created), "mergedAt": merged, "isDraft": draft,
            "headRefOid": HEAD, "author": {"login": author},
            "reviews": {"pageInfo": {"hasNextPage": more_reviews}, "nodes": list(reviews)}}


def token(text, occurrence=1):
    """The binding token of a normalized text, built here and not by the workflow."""
    return base64.urlsafe_b64encode(text.encode("utf-8")).decode("ascii").rstrip("=") + f".{occurrence}"


def body_with(*items, closes=5):
    return f"## Task\n\nCloses #{closes}\n\n## Found and left\n\n" + "".join(f"- {item}\n" for item in items)


def comment(*rows, association="OWNER", kind="User"):
    return {"body": "\n".join(rows), "authorAssociation": association, "author": {"login": "someone", "__typename": kind}}


def triaged(*rows, **who):
    return comment("Found and left: triaged", *rows, **who)


def found_pull(number, body, *comments, merged=None, title="A change", total=None, more=False):
    return {"number": number, "title": title, "url": f"https://github.com/owner/repo/pull/{number}",
            "mergedAt": merged or days_ago(1), "body": body,
            "comments": {"totalCount": len(comments) if total is None else total, "pageInfo": {"hasNextPage": more},
                         "nodes": list(comments)}}


class FakeGitHub:
    def __init__(self, issues=(), merged=(), opened=(), found=(), found_reported=None, found_stops_at=None,
                 found_page_info=True, comment_fails=False, opened_reported=None, opened_unread_page=False,
                 merged_reported=None, merged_unread_page=False, no_page_info=()):
        self.issues, self.merged, self.opened = list(issues), merged, opened
        self.found, self.found_reported, self.found_stops_at = found, found_reported, found_stops_at
        self.found_page_info, self.comment_fails = found_page_info, comment_fails
        self.opened_reported, self.opened_unread_page = opened_reported, opened_unread_page
        self.merged_reported, self.merged_unread_page, self.no_page_info = merged_reported, merged_unread_page, no_page_info
        self.calls, self.comments, self.events, self.summary = [], [], [], ""

    def found_page(self, command):
        """One page of 50 of the "Found and left" search, which the report reads page by page."""
        if isinstance(self.found, str):
            return subprocess.CompletedProcess(command, 1, "", self.found)
        start = next((int(argument.split("=")[1]) for argument in command if argument.startswith("endCursor=")), 0)
        if self.found_stops_at is not None and start >= self.found_stops_at:
            return subprocess.CompletedProcess(command, 1, "", "HTTP 502")
        entries = list(self.found)
        more = start + 50 < len(entries)
        search = {"issueCount": len(entries) if self.found_reported is None else self.found_reported,
                  "nodes": entries[start:start + 50]}
        if self.found_page_info:
            search["pageInfo"] = {"hasNextPage": more, "endCursor": str(start + 50) if more else None}
        return subprocess.CompletedProcess(command, 0, json.dumps({"data": {"search": search}}), "")

    def __call__(self, command, **kwargs):
        self.calls.append(list(command))
        if command[:3] == ["gh", "issue", "list"]:
            return subprocess.CompletedProcess(command, 0, json.dumps(self.issues), "")
        if command[:3] == ["gh", "issue", "comment"]:
            self.events.append("comment attempted")
            if self.comment_fails:
                return subprocess.CompletedProcess(command, 1, "", "HTTP 422: Body is too long")
            self.comments.append((command[3], command[command.index("--body") + 1]))
            return subprocess.CompletedProcess(command, 0, "", "")
        if command[:3] == ["gh", "api", "graphql"] and "--slurp" not in command:
            return self.found_page(command)
        if command[:3] == ["gh", "api", "graphql"]:
            search = next(argument for argument in command if argument.startswith("q="))
            answer = self.merged if "is:merged" in search else self.opened
            if isinstance(answer, str):
                return subprocess.CompletedProcess(command, 1, "", answer)
            # two pages, as `--paginate --slurp` returns them
            which = "opened" if "is:open" in search else "merged"
            reported = self.opened_reported if which == "opened" else self.merged_reported
            count = len(answer) if reported is None else reported
            unread = self.opened_unread_page if which == "opened" else self.merged_unread_page
            pages = [{"data": {"search": {"issueCount": count, "pageInfo": {"hasNextPage": True, "endCursor": "1"}, "nodes": list(answer)}}},
                     {"data": {"search": {"issueCount": count, "pageInfo": {"hasNextPage": unread, "endCursor": "2" if unread else None}, "nodes": []}}}]
            if which in self.no_page_info:
                for page in pages:
                    del page["data"]["search"]["pageInfo"]
            return subprocess.CompletedProcess(command, 0, json.dumps(pages), "")
        raise AssertionError(f"unexpected command: {command}")


class Log(io.StringIO):
    """Standard output that notes, for the order test, when the report reached the log."""
    def __init__(self, fake):
        super().__init__()
        self.fake = fake

    def write(self, text):
        if "# Backlog reconciliation" in text and hasattr(self.fake, "events"):
            self.fake.events.append("report in the log")
        return super().write(text)


def run_report(fake, **env):
    output = Log(fake)
    with tempfile.TemporaryDirectory() as folder:
        environment = {**DEFAULT_ENV, "GITHUB_STEP_SUMMARY": os.path.join(folder, "summary.md"), **env}
        with mock.patch.dict(os.environ, environment, clear=False), mock.patch.object(subprocess, "run", fake), \
                contextlib.redirect_stdout(output):
            try:
                exec(compile(embedded_script(), str(WORKFLOW), "exec"), {"__name__": "backlog_review"})
            except SystemExit as stop:
                code = stop.code
            else:
                raise AssertionError("the report must end with sys.exit")
            fake.summary = pathlib.Path(environment["GITHUB_STEP_SUMMARY"]).read_text(encoding="utf-8")
    return (0 if code is None else int(code)), output.getvalue()


def section(report, title_start):
    """The bullet lines of the section whose title starts with `title_start`."""
    lines = report.splitlines()
    start = next(index for index, line in enumerate(lines) if line.startswith("## " + title_start))
    items = []
    for line in lines[start + 1:]:
        if line.startswith("## "):
            break
        if line.startswith("- "):
            items.append(line[2:])
    return items


class TriageTests(unittest.TestCase):
    def test_open_tasks_without_the_ready_label_are_the_triage_list(self):
        fake = FakeGitHub(issues=[issue(1, title="Bare"), issue(2, "P2", "kind:chore", title="Labelled"),
                                  issue(3, "P2", "kind:chore", "status:ready", title="Ready")])
        code, report = run_report(fake)
        self.assertEqual(code, 0, report)
        self.assertEqual(section(report, "Triage"), ["#1 Bare (no priority, no category)", "#2 Labelled"])

    def test_blocked_does_not_stand_in_for_a_priority(self):
        fake = FakeGitHub(issues=[issue(4, "blocked:owner", "kind:chore", "status:ready", title="Blocked only"),
                                  issue(5, "P1", "blocked:owner", "kind:chore", "status:ready", title="Blocked beside")])
        _, report = run_report(fake)
        self.assertEqual(section(report, "Triage"), ["none"])
        self.assertEqual(section(report, READY_UNLABELLED), ["#4 Blocked only (no priority)"])
        self.assertEqual(section(report, "Owner-blocked"), ["#4 Blocked only", "#5 Blocked beside"])

    def test_the_notebook_issue_and_a_tracking_parent_are_not_missing_anything(self):
        fake = FakeGitHub(issues=[issue(66, title="Backlog"), issue(7, "kind:tracking", title="Parent")])
        _, report = run_report(fake, REVIEW_ISSUE="66")
        self.assertEqual(section(report, "Triage"), ["#7 Parent"])
        self.assertEqual(fake.comments[0][0], "66")

    def test_the_closing_line_no_longer_asks_to_propose_before_filing(self):
        _, report = run_report(FakeGitHub())
        self.assertNotIn("propose, wait for approval, then file", report)
        self.assertIn("Filing needs no approval", report)


READY_UNLABELLED = "Carries `status:ready` without one priority and one category"
NOTEBOOK_FLAG = "The notebook issue could not be identified: "
NOTHING_LEFT_OUT = ". Nothing is left out of this list, and the notebook, if there is one, may be among the entries."


def triage_flag(report):
    """The flag line of the Triage section, or None: the one line there that is no list item."""
    lines = report.splitlines()
    start = next(index for index, line in enumerate(lines) if line.startswith("## Triage"))
    end = next(index for index in range(start + 1, len(lines)) if lines[index].startswith("## "))
    extra = [line for line in lines[start + 1:end] if line and not line.startswith("- ")]
    return extra[0] if len(extra) == 1 else (None if not extra else extra)


class NotebookTests(unittest.TestCase):
    """Conductor #194, criterion 1: only the exactly configured open notebook leaves Triage."""

    ISSUES = [issue(66, "kind:tracking", title="Backlog"), issue(7, "kind:tracking", title="Parent"),
              issue(8, "P2", "kind:chore", title="Waiting")]
    EVERYTHING = ["#66 Backlog", "#7 Parent", "#8 Waiting"]

    def test_the_configured_open_notebook_is_left_out_without_a_flag(self):
        code, report = run_report(FakeGitHub(issues=self.ISSUES), REVIEW_ISSUE="66")
        self.assertEqual(code, 0, report)
        self.assertEqual(section(report, "Triage"), ["#7 Parent", "#8 Waiting"])
        self.assertIsNone(triage_flag(report))
        self.assertNotIn(NOTEBOOK_FLAG, report)

    def test_an_unset_variable_leaves_nothing_out_and_flags_it(self):
        for value in ("", "   "):
            with self.subTest(value=value):
                code, report = run_report(FakeGitHub(issues=self.ISSUES), REVIEW_ISSUE=value)
                self.assertEqual(code, 0, report)
                self.assertEqual(section(report, "Triage"), self.EVERYTHING)
                self.assertEqual(triage_flag(report), NOTEBOOK_FLAG + "`CONDUCTOR_BACKLOG_REVIEW_ISSUE` is not set" + NOTHING_LEFT_OUT)

    def test_a_variable_that_is_not_a_plain_issue_number_leaves_nothing_out_and_flags_it(self):
        for value in ("backlog", "#66", "66a", "066", "-66", "6 6", "66.0", "\u0666\u0666"):
            with self.subTest(value=value):
                fake = FakeGitHub(issues=self.ISSUES)
                code, report = run_report(fake, REVIEW_ISSUE=value)
                self.assertEqual(section(report, "Triage"), self.EVERYTHING)
                self.assertEqual(triage_flag(report),
                                 NOTEBOOK_FLAG + "`CONDUCTOR_BACKLOG_REVIEW_ISSUE` is not a plain issue number" + NOTHING_LEFT_OUT)
                # The exit status is decided as before: the post is attempted with the value as given.
                self.assertEqual(code, 0, report)
                self.assertEqual(fake.comments[0][0], value)

    def test_a_variable_that_names_no_open_issue_leaves_nothing_out_and_flags_it(self):
        fake = FakeGitHub(issues=self.ISSUES)
        code, report = run_report(fake, REVIEW_ISSUE="99")
        self.assertEqual(code, 0, report)
        self.assertEqual(section(report, "Triage"), self.EVERYTHING)
        self.assertEqual(triage_flag(report), NOTEBOOK_FLAG + "`CONDUCTOR_BACKLOG_REVIEW_ISSUE` names #99, which is not among "
                         "the open issues this report read" + NOTHING_LEFT_OUT)
        self.assertEqual(fake.comments[0][0], "99")

    def test_no_label_decides_the_notebook(self):
        # A tracking record without the readiness label is never taken for the notebook.
        issues = [issue(66, title="Backlog"), issue(7, "kind:tracking", title="Parent")]
        _, report = run_report(FakeGitHub(issues=issues), REVIEW_ISSUE="66")
        self.assertEqual(section(report, "Triage"), ["#7 Parent"])
        _, report = run_report(FakeGitHub(issues=issues))
        self.assertEqual(section(report, "Triage"), ["#66 Backlog (no priority, no category)", "#7 Parent"])

    def test_a_failed_post_fails_the_run_as_before_whatever_the_flag_says(self):
        for value in ("66", "99", "backlog"):
            with self.subTest(value=value):
                code, _ = run_report(FakeGitHub(issues=self.ISSUES, comment_fails=True), REVIEW_ISSUE=value)
                self.assertEqual(code, 1)

    def test_a_configured_notebook_that_is_ready_is_not_in_triage_either(self):
        issues = [issue(66, "kind:tracking", "status:ready", title="Backlog"), issue(8, "P2", "kind:chore", title="Waiting")]
        _, report = run_report(FakeGitHub(issues=issues), REVIEW_ISSUE="66")
        self.assertEqual(section(report, "Triage"), ["#8 Waiting"])
        self.assertIsNone(triage_flag(report))


class ReadyWithoutLabelsTests(unittest.TestCase):
    """Conductor #194, criterion 2: a Ready record that lacks a label has a section of its own."""

    def test_a_ready_record_without_a_priority_or_a_category_is_in_its_own_section(self):
        issues = [issue(1, "kind:chore", "status:ready", title="No priority"), issue(2, "P2", "status:ready", title="No category"),
                  issue(3, "P2", "kind:chore", "kind:bug", "status:ready", title="Two categories"),
                  issue(4, "status:ready", title="Neither")]
        code, report = run_report(FakeGitHub(issues=issues))
        self.assertEqual(code, 0, report)
        self.assertEqual(section(report, READY_UNLABELLED), ["#1 No priority (no priority)", "#2 No category (no category)",
                                                             "#3 Two categories (no category)", "#4 Neither (no priority, no category)"])
        self.assertEqual(section(report, "Triage"), ["none"])

    def test_a_ready_record_with_both_is_in_neither(self):
        _, report = run_report(FakeGitHub(issues=[issue(1, "P2", "kind:chore", "status:ready", title="Complete")]))
        self.assertEqual(section(report, READY_UNLABELLED), ["none"])
        self.assertEqual(section(report, "Triage"), ["none"])

    def test_a_ready_tracking_parent_without_a_priority_is_not_listed(self):
        _, report = run_report(FakeGitHub(issues=[issue(7, "kind:tracking", "status:ready", title="Parent")]))
        self.assertEqual(section(report, READY_UNLABELLED), ["none"])
        self.assertEqual(section(report, "Triage"), ["none"])

    def test_a_record_that_is_not_ready_and_lacks_a_label_stays_in_triage_with_its_note(self):
        issues = [issue(1, "kind:chore", title="No priority"), issue(2, "P2", title="No category")]
        _, report = run_report(FakeGitHub(issues=issues), REVIEW_ISSUE="66")
        self.assertEqual(section(report, "Triage"), ["#1 No priority (no priority)", "#2 No category (no category)"])
        self.assertEqual(section(report, READY_UNLABELLED), ["none"])

    def test_the_section_follows_triage_and_changes_no_exit_status(self):
        code, report = run_report(FakeGitHub(issues=[issue(1, "status:ready", title="Neither")]))
        self.assertEqual(code, 0, report)
        self.assertLess(report.index("## Triage: open without `status:ready`\n"), report.index("## " + READY_UNLABELLED))
        self.assertNotIn("carries `status:ready`", report)


class UnreadMergeTests(unittest.TestCase):
    def test_merged_pull_request_without_a_review_is_listed(self):
        fake = FakeGitHub(merged=[pull(10, merged=days_ago(1), title="Unread"), pull(11, review(), merged=days_ago(1))])
        code, report = run_report(fake)
        self.assertEqual(code, 0, report)
        items = section(report, "Merged since 2026-11-23")
        self.assertEqual(len(items), 1, items)
        self.assertTrue(items[0].startswith("#10 Unread (merged "), items)

    def test_a_merge_before_the_cutover_is_not_listed(self):
        fake = FakeGitHub(merged=[pull(140, merged="2026-11-23T17:41:02Z"), pull(141, merged="2026-11-23T18:27:56Z", title="Cutover")])
        _, report = run_report(fake)
        self.assertEqual([item.split(" (")[0] for item in section(report, "Merged since")], ["#141 Cutover"])
        search = next(argument for call in fake.calls for argument in call if argument.startswith("q=") and "is:merged" in argument)
        self.assertEqual(search, "q=repo:owner/repo is:pr is:merged merged:>=2026-11-23")

    def test_a_review_counts_as_linked_task_counts_it(self):
        counted = [review("grok-conductor"), review("codex", state="APPROVED"), review("codex", commit=OLD),
                   review("author", body="Reviewer: claude, read after the merge")]
        ignored = [review("author", body="Thanks, fixed."), review("stranger", association="NONE"),
                   review("codex", state="PENDING"), review("codex", state="DISMISSED")]
        merged = [pull(20 + index, entry, merged=days_ago(1)) for index, entry in enumerate(counted)]
        merged += [pull(40 + index, entry, merged=days_ago(1)) for index, entry in enumerate(ignored)]
        _, report = run_report(FakeGitHub(merged=merged))
        self.assertEqual([item.split(" ")[0] for item in section(report, "Merged since")], ["#40", "#41", "#42", "#43"])


OPEN = "Open pull requests on which no counted review of the current head was found (head arrival unknown; not a staleness list)"
OPEN_LINK = "https://github.com/owner/repo/pulls?q=is:pr+is:open"
MAY_BE_INCOMPLETE = "This list reflects only what GitHub returned in this run and may be incomplete. "
NO_SIGN = "Status: no sign of incompleteness was detected, which is not proof of completeness. "
UNVERIFIED = "Status: incomplete or unverified: "


def open_text(report):
    """The whole section of open pull requests, title included, up to the next section."""
    start = report.index("## " + OPEN)
    return report[start:report.index("\n## ", start + 1)]


def open_note(report):
    """The first line of the section, under its title."""
    return open_text(report).splitlines()[2]


def opened_line(number, days, title="A change", extra=""):
    date = (NOW - datetime.timedelta(days=days)).date()
    return (f"[#{number}](https://github.com/owner/repo/pull/{number}) {title} "
            f"(head {HEAD[:7]}: arrival unknown; pull request opened {date}, {days} days open{extra})")


class UnreviewedHeadTests(unittest.TestCase):
    def test_a_pull_request_opened_an_hour_ago_with_no_review_of_its_head_is_listed(self):
        fresh = pull(50, title="Fresh")
        fresh["createdAt"] = (NOW - datetime.timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        code, report = run_report(FakeGitHub(opened=[fresh]))
        self.assertEqual(code, 0, report)
        self.assertEqual(section(report, OPEN), [opened_line(50, 0, "Fresh")])

    def test_a_counted_review_of_the_head_takes_a_pull_request_off_the_list(self):
        _, report = run_report(FakeGitHub(opened=[pull(51, review(), created=9)]))
        self.assertEqual(section(report, OPEN), ["none found in the returned data"])

    def test_a_review_of_an_earlier_commit_is_not_a_review_of_the_head(self):
        _, report = run_report(FakeGitHub(opened=[pull(53, review(commit=OLD), created=20, draft=True)]))
        self.assertEqual(section(report, OPEN), [opened_line(53, 20, extra=", draft")])

    def test_an_old_commit_pushed_yesterday_shows_the_opening_and_no_other_number(self):
        _, report = run_report(FakeGitHub(opened=[pull(54, created=30)]))
        line = section(report, OPEN)[0]
        self.assertIn(f"arrival unknown; pull request opened {(NOW - datetime.timedelta(days=30)).date()}, 30 days open", line)
        without = line.replace(str((NOW - datetime.timedelta(days=30)).date()), "").replace("[#54](https://github.com/owner/repo/pull/54)", "").replace(HEAD[:7], "")
        self.assertEqual(re.findall(r"[0-9]+", without), ["30"])

    def test_the_stale_period_does_not_change_this_section_and_the_oldest_opening_is_first(self):
        fake = FakeGitHub(opened=[pull(60, created=1, title="Newer"), pull(61, created=40, title="Older")])
        _, report = run_report(fake)
        self.assertEqual(section(report, OPEN), [opened_line(61, 40, "Older"), opened_line(60, 1, "Newer")])
        _, moved = run_report(fake, STALE_DAYS="2")
        self.assertEqual(open_text(moved), open_text(report))
        self.assertIn("## Priority untouched for more than 2 days", moved)

    def test_the_section_claims_no_wait_no_staleness_and_no_completeness(self):
        listed = FakeGitHub(opened=[pull(62, created=12), pull(63, review(commit=OLD), created=3, more_reviews=True)])
        for fake in (listed, FakeGitHub(), FakeGitHub(opened=[None, pull(64)], opened_reported=9, opened_unread_page=True)):
            _, report = run_report(fake)
            text = open_text(report)
            for phrase in ("unreviewed for", "no review"):
                self.assertNotIn(phrase, text)
            for word in ("waiting", "stale", "since", "complete"):
                self.assertNotRegex(text, rf"(?i)\b{word}\b")
            self.assertNotIn("- none\n", text + "\n")

    def test_the_first_line_always_says_the_data_may_be_incomplete_and_gives_the_manual_path(self):
        for fake in (FakeGitHub(), FakeGitHub(opened=[pull(65)]), FakeGitHub(opened="HTTP 502")):
            _, report = run_report(fake)
            note = open_note(report)
            self.assertTrue(note.startswith("Status: "), note)
            self.assertIn(MAY_BE_INCOMPLETE, note)
            self.assertTrue(note.endswith(f"Manual path: [open pull requests]({OPEN_LINK})."), note)
        _, report = run_report(FakeGitHub(opened=[pull(65)]))
        self.assertEqual(open_note(report), NO_SIGN + MAY_BE_INCOMPLETE + f"Manual path: [open pull requests]({OPEN_LINK}).")

    def test_a_search_that_reports_more_than_it_returned_is_incomplete_or_unverified(self):
        code, report = run_report(FakeGitHub(opened=[pull(66)], opened_reported=3))
        self.assertEqual(code, 0)
        self.assertTrue(open_note(report).startswith(UNVERIFIED + "the search reports 3 results and 1 were received. "), open_note(report))
        self.assertNotIn("no sign", open_note(report))
        self.assertEqual(len(section(report, OPEN)), 1)

    def test_a_search_with_an_unread_further_page_is_incomplete_or_unverified(self):
        code, report = run_report(FakeGitHub(opened=[pull(67)], opened_unread_page=True))
        self.assertEqual(code, 0)
        self.assertTrue(open_note(report).startswith(UNVERIFIED + "the search has a further page that was not read"), open_note(report))

    def test_an_empty_entry_in_the_answer_is_named_and_does_not_crash(self):
        code, report = run_report(FakeGitHub(opened=[None, pull(68)], opened_reported=2))
        self.assertEqual(code, 0, report)
        self.assertTrue(open_note(report).startswith(UNVERIFIED + "1 entries of the search came back empty in place of a pull request. "), open_note(report))
        self.assertEqual(section(report, OPEN), [opened_line(68, 30)])

    def test_reviews_with_a_further_page_and_no_counted_head_review_are_not_fully_read(self):
        entry = pull(69, review(commit=OLD), review("stranger", association="NONE"), created=5, more_reviews=True)
        _, report = run_report(FakeGitHub(opened=[entry]))
        self.assertEqual(section(report, OPEN), [opened_line(69, 5, extra="; reviews not fully read: a review of this head may exist")])

    def test_reviews_with_a_further_page_and_a_counted_head_review_are_not_listed(self):
        _, report = run_report(FakeGitHub(opened=[pull(70, review(), more_reviews=True)]))
        self.assertEqual(section(report, OPEN), ["none found in the returned data"])

    def test_a_missing_head_and_missing_reviews_are_listed_as_not_verified(self):
        headless, bare = pull(71, review(), created=4, title="Headless"), pull(72, created=3, title="Bare")
        headless["headRefOid"] = None
        del bare["reviews"]
        code, report = run_report(FakeGitHub(opened=[headless, bare]))
        self.assertEqual(code, 0, report)
        date = lambda days: (NOW - datetime.timedelta(days=days)).date()
        self.assertEqual(section(report, OPEN), [
            f"[#71](https://github.com/owner/repo/pull/71) Headless (head unknown: arrival unknown; pull request opened {date(4)}, 4 days open; not verified: head SHA missing)",
            f"[#72](https://github.com/owner/repo/pull/72) Bare (head {HEAD[:7]}: arrival unknown; pull request opened {date(3)}, 3 days open; not verified: reviews missing)"])

    def test_an_unreadable_open_search_is_named_in_the_section_and_fails_the_run_as_before(self):
        code, report = run_report(FakeGitHub(opened="HTTP 403: Resource not accessible by integration"))
        self.assertEqual(code, 1, report)
        self.assertIn("HTTP 403", section(report, OPEN)[0])
        self.assertTrue(open_note(report).startswith(UNVERIFIED + "the search could not be read"), open_note(report))
        self.assertEqual(report.count("::error::"), 1)

    def test_the_workflow_reads_no_commit_date_and_no_push_time(self):
        text = WORKFLOW.read_text(encoding="utf-8")
        self.assertNotIn("committedDate", text)
        self.assertNotIn("/activity", text)
        self.assertNotIn("pushedDate", text)
        self.assertNotIn("for more than {stale_after.days} days\", waiting", text)


MERGED = "Merged since 2026-11-23"
MERGED_LINK = "https://github.com/owner/repo/pulls?q=is%3Apr+is%3Amerged+merged%3A%3E%3D2026-11-23"
PARTIAL_REVIEWS = "the reviews of 1 pull requests were not fully read (a further page, or no page information)"


def status_of(report, title_start):
    """The status line that opens the section whose title starts with `title_start`."""
    lines = report.splitlines()
    return lines[next(index for index, line in enumerate(lines) if line.startswith("## " + title_start)) + 2]


def link(number):
    return f"https://github.com/owner/repo/pull/{number}"


class SearchLimitTests(unittest.TestCase):
    """Conductor #193: each review section opens with a status line and is never silently complete."""

    def thousand(self, **fields):
        return [pull(1000 + index, review(), **fields) for index in range(1000)]

    def test_a_search_that_reports_more_than_the_cap_returns_is_incomplete(self):
        code, report = run_report(FakeGitHub(merged=self.thousand(merged=days_ago(1)), merged_reported=1200,
                                             opened=self.thousand(), opened_reported=1200))
        self.assertEqual(code, 0)
        status = status_of(report, MERGED)
        self.assertTrue(status.startswith(UNVERIFIED + "the search reports 1200 results and 1000 were received; the search is at or above the 1000 results"), status)
        self.assertTrue(status.endswith(f"Manual path: [merged pull requests since the cutover date]({MERGED_LINK})."), status)
        self.assertTrue(open_note(report).startswith(UNVERIFIED + "the search reports 1200 results and 1000 were received; "), open_note(report))
        self.assertIn(OPEN_LINK, open_note(report))

    def test_a_search_that_returns_exactly_the_cap_is_incomplete_or_unverified(self):
        code, report = run_report(FakeGitHub(merged=self.thousand(merged=days_ago(1)), opened=self.thousand()))
        self.assertEqual(code, 0)
        for status in (status_of(report, MERGED), open_note(report)):
            self.assertTrue(status.startswith(UNVERIFIED + "the search is at or above the 1000 results one search can return"), status)
            self.assertNotIn("were received", status)

    def test_a_search_whose_page_state_is_unknown_is_incomplete_or_unverified(self):
        fake = FakeGitHub(merged=[pull(80, review(), merged=days_ago(1))], opened=[pull(81, review())], no_page_info=("merged", "opened"))
        code, report = run_report(fake)
        self.assertEqual(code, 0)
        for status in (status_of(report, MERGED), open_note(report)):
            self.assertTrue(status.startswith(UNVERIFIED + "the search has a further page that was not read, or did not say whether it has one"), status)
        code, report = run_report(FakeGitHub(merged=[pull(80, review(), merged=days_ago(1))], merged_unread_page=True))
        self.assertEqual(code, 0)
        self.assertIn(MERGED_LINK, status_of(report, MERGED))
        self.assertTrue(status_of(report, MERGED).startswith(UNVERIFIED), report)

    def test_reviews_whose_page_state_is_unknown_are_incomplete_or_unverified(self):
        for state in ({}, {"pageInfo": None}, {"pageInfo": {"hasNextPage": None}}):
            with self.subTest(state=state):
                unread, reviewed, waiting = pull(82, merged=days_ago(1), title="Unread"), pull(83, review(), merged=days_ago(1)), pull(84, title="Open")
                for entry in (unread, reviewed, waiting):
                    entry["reviews"] = {"nodes": entry["reviews"]["nodes"], **state}
                code, report = run_report(FakeGitHub(merged=[unread, reviewed], opened=[waiting]))
                self.assertEqual(code, 0)
                status = status_of(report, MERGED)
                self.assertTrue(status.startswith(UNVERIFIED + "the reviews of 2 pull requests were not fully read"), status)
                self.assertTrue(status.endswith(f"not read in full: {link(82)}, {link(83)}."), status)
                self.assertEqual(len(section(report, MERGED)), 1)
                self.assertTrue(section(report, MERGED)[0].endswith("; reviews not fully read: a review may exist)"))
                self.assertTrue(open_note(report).endswith(f"not read in full: {link(84)}."), open_note(report))
                self.assertIn("reviews not fully read: their page state is unknown, a review of this head may exist", section(report, OPEN)[0])

    def test_reviews_with_a_further_page_name_the_pull_request_as_not_fully_read(self):
        merged = [pull(85, merged=days_ago(2), title="Unread", more_reviews=True), pull(86, review(), merged=days_ago(1), more_reviews=True),
                  pull(87, review(), merged=days_ago(1))]
        code, report = run_report(FakeGitHub(merged=merged, opened=[pull(88, review(), more_reviews=True)]))
        self.assertEqual(code, 0)
        status = status_of(report, MERGED)
        self.assertEqual(status, UNVERIFIED + "the reviews of 2 pull requests were not fully read (a further page, or no page information). "
                         f"Manual path: [merged pull requests since the cutover date]({MERGED_LINK}); not read in full: {link(85)}, {link(86)}.")
        items = section(report, MERGED)
        self.assertEqual(len(items), 1, items)
        self.assertTrue(items[0].startswith("#85 Unread (merged "), items)
        self.assertTrue(items[0].endswith("; reviews not fully read: a review may exist)"), items)
        self.assertEqual(open_note(report), UNVERIFIED + PARTIAL_REVIEWS + ". " + MAY_BE_INCOMPLETE
                         + f"Manual path: [open pull requests]({OPEN_LINK}); not read in full: {link(88)}.")
        self.assertEqual(section(report, OPEN), ["none found in the returned data"])

    def test_a_search_and_reviews_read_in_full_below_the_cap_are_complete_and_list_what_they_listed_before(self):
        merged = [pull(90, merged=days_ago(2), title="Unread"), pull(91, review(), merged=days_ago(1)), pull(92, merged="2026-11-23T17:00:00Z")]
        code, report = run_report(FakeGitHub(merged=merged, opened=[pull(93, review()), pull(94, created=3, title="Open")]))
        self.assertEqual(code, 0)
        self.assertEqual(status_of(report, MERGED), "Status: complete.")
        self.assertEqual(section(report, MERGED), [f"#90 Unread (merged {(NOW - datetime.timedelta(days=2)).date()})"])
        self.assertNotIn(MERGED_LINK, report)
        self.assertEqual(open_note(report), NO_SIGN + MAY_BE_INCOMPLETE + f"Manual path: [open pull requests]({OPEN_LINK}).")
        self.assertEqual(section(report, OPEN), [opened_line(94, 3, "Open")])

    def test_an_unreadable_search_is_never_complete_and_still_fails_the_run(self):
        code, report = run_report(FakeGitHub(merged="HTTP 403: Resource not accessible by integration"))
        self.assertEqual(code, 1, report)
        status = status_of(report, MERGED)
        self.assertTrue(status.startswith(UNVERIFIED + "the search could not be read (gh api graphql exit 1): HTTP 403"), status)
        self.assertTrue(status.endswith(f"Manual path: [merged pull requests since the cutover date]({MERGED_LINK})."), status)
        self.assertIn("HTTP 403", section(report, MERGED)[0])
        self.assertEqual(report.count("::error::"), 1)

    def test_the_header_states_both_limits(self):
        header = WORKFLOW.read_text(encoding="utf-8").split("\nname:")[0]
        self.assertIn("1,000 results", header)
        self.assertIn("suspected, not verified, for the GraphQL", header)
        self.assertIn("first 100 reviews of each pull request and does not paginate them", header)
        self.assertNotIn("reviews(first: 100, after", WORKFLOW.read_text(encoding="utf-8"))
        self.assertIn('REVIEW_CUTOVER = "2026-11-23T18:27:56Z"', WORKFLOW.read_text(encoding="utf-8"))


class FailureTests(unittest.TestCase):
    def test_unreadable_pull_requests_are_named_in_the_report_and_fail_the_run(self):
        fake = FakeGitHub(issues=[issue(1, title="Bare")], merged="HTTP 403: Resource not accessible by integration", opened=[])
        code, report = run_report(fake, REVIEW_ISSUE="66")
        self.assertEqual(code, 1, report)
        self.assertIn("HTTP 403", section(report, "Merged since")[0])
        self.assertEqual(section(report, "Triage"), ["#1 Bare (no priority, no category)"])
        self.assertEqual(report.count("::error::"), 1)
        self.assertEqual(len(fake.comments), 1)


class WorkflowShapeTests(unittest.TestCase):
    def setUp(self):
        self.text = WORKFLOW.read_text(encoding="utf-8")

    def test_the_schedule_is_unchanged_and_reviews_can_be_read(self):
        self.assertIn('    - cron: "0 6 * * 1"', self.text)
        self.assertIn("permissions:\n  contents: read\n  issues: write\n  pull-requests: read\n", self.text)
        self.assertIn("timeout-minutes: 5", self.text)

    def test_the_cutover_is_a_constant_and_not_a_variable(self):
        self.assertIn('REVIEW_CUTOVER = "2026-11-23T18:27:56Z"', self.text)
        self.assertNotIn("vars.CONDUCTOR_REVIEW_CUTOVER", self.text)
        self.assertIn('FOUND_CUTOVER = "2026-11-28T18:17:00Z"', self.text)
        self.assertNotIn("vars.CONDUCTOR_FOUND_CUTOVER", self.text)

    def test_the_report_only_reads_and_comments(self):
        self.assertIn("on:\n  schedule:\n    - cron: \"0 6 * * 1\"\n  workflow_dispatch:\npermissions:\n", self.text)
        self.assertNotIn("issue create", self.text)
        self.assertNotIn("mutation", self.text)
        self.assertEqual(self.text.count('"gh", "issue", "comment"'), 1)


FOUND = "Found and left, not yet triaged"


def found_text(report):
    """The whole "Found and left" section of a report, up to its closing sentence."""
    return report[report.index("## " + FOUND):report.index("Anything arising from this report")]


def found_of(*pulls, **options):
    fake = FakeGitHub(found=list(pulls), **options)
    code, report = run_report(fake)
    return code, found_text(report), fake


class FoundAndLeftParsingTests(unittest.TestCase):
    def test_a_merged_pull_request_with_two_lines_is_listed_with_its_url_and_one_before_the_cutover_is_not(self):
        code, text, fake = found_of(found_pull(200, body_with("First finding", "Second finding"), title="Recent"),
                                    found_pull(150, body_with("Old finding"), merged="2026-11-28T18:16:59Z", title="Early"))
        self.assertEqual(code, 0, text)
        self.assertIn("- [#200 Recent](https://github.com/owner/repo/pull/200), merged ", text)
        self.assertIn(", closed #5", text)
        for line in ("First finding", "Second finding"):
            self.assertIn(f"untriaged: no disposition line binds to it (key `", text)
            self.assertIn(f"): {line}\n    - token: `{token(line)}`", text)
        self.assertNotIn("#150", text)
        self.assertNotIn("Old finding", text)
        search = [argument for call in fake.calls if "--slurp" not in call for argument in call if argument.startswith("q=")]
        self.assertEqual(search, ["q=repo:owner/repo is:pr is:merged merged:>=2026-11-28"])

    def test_each_dropped_form_is_not_a_candidate(self):
        dropped = {
            "an HTML comment": "- <!-- - Hidden finding -->\n<!--\n- Hidden in a block\n-->",
            "the template placeholder": "- Findings proposed as new records or added as comments on existing ones, not done here:",
            "a none line": "- None.",
            "a horizontal rule": "---\n* * *",
            "a generated-by line": "- _Generated by [Claude Code](https://claude.ai/code)_\n🤖 Generated with [Claude Code](https://claude.com/claude-code)",
            "a link to an assistant's session": "- https://claude.ai/code/session_01ABC\nhttps://claude.ai/code/session_01ABC",
            "embedded HTML": "- <sub>built by a tool</sub>\n<details><summary>log</summary></details>",
        }
        for name, block in dropped.items():
            with self.subTest(name):
                _, text, _ = found_of(found_pull(201, f"## Found and left\n\n- Kept finding\n{block}\n\n## Notes\n\n- Not in the section\n"))
                self.assertEqual(text.count("untriaged"), 1, text)
                self.assertIn("): Kept finding\n", text)
                self.assertNotIn("Not in the section", text)

    def test_a_section_holding_only_dropped_forms_has_nothing_to_triage(self):
        _, text, _ = found_of(found_pull(202, "## Found and left\n\n- none\n"))
        self.assertNotIn("#202", text)
        self.assertIn("1 have nothing left to triage", text)

    def test_a_body_with_no_section_is_reported_as_no_section_and_not_as_empty(self):
        _, text, _ = found_of(found_pull(203, "## Task\n\nCloses #5\n", title="Bare"))
        self.assertIn("- [#203 Bare](https://github.com/owner/repo/pull/203), merged ", text)
        self.assertIn(": no section (", text)
        self.assertIn("1 have no section", text)
        self.assertIn("0 have nothing left to triage", text)

    def test_a_wrapped_list_item_is_one_candidate_and_other_text_is_counted(self):
        _, text, _ = found_of(found_pull(204, "## Found and left\n\nA sentence that is no list item.\n\n1. A finding that\n   wraps\n"))
        self.assertIn(f"- token: `{token('A finding that wraps')}`", text)
        self.assertIn("also holds 1 lines that are not list items", text)


class FoundAndLeftDispositionTests(unittest.TestCase):
    def test_all_candidates_bound_in_another_order_leave_the_section(self):
        code, text, _ = found_of(found_pull(210, body_with("Alpha", "Beta"),
                                            triaged(f"{token('Beta')} not work: a note", f"{token('Alpha')} filed #12")))
        self.assertEqual(code, 0)
        self.assertNotIn("#210", text)
        self.assertIn("- none", text)
        self.assertIn("Status: complete.", text)

    def test_a_same_count_replacement_clears_only_the_bound_candidate(self):
        _, text, _ = found_of(found_pull(211, body_with("Alpha", "Beta"),
                                         triaged(f"{token('Alpha')} filed #12", f"{token('Gamma')} filed #13")))
        self.assertNotIn("): Alpha", text)
        self.assertIn("untriaged: no disposition line binds to it (key `", text)
        self.assertIn("): Beta\n", text)
        self.assertEqual(text.count("orphan disposition line ("), 1, text)
        self.assertIn('occurrence 1 of "Gamma", filed #13', text)

    def test_a_candidate_reworded_after_triage_is_untriaged_beside_the_orphan_of_its_old_text(self):
        _, text, _ = found_of(found_pull(212, body_with("Alpha, reworded"), triaged(f"{token('Alpha')} existing #12")))
        self.assertIn("): Alpha, reworded\n", text)
        self.assertIn('occurrence 1 of "Alpha", existing #12', text)

    def test_identical_candidates_need_one_line_per_occurrence(self):
        _, text, _ = found_of(found_pull(213, body_with("Same", "Same"),
                                         triaged(f"{token('Same', 1)} filed #1", f"{token('Same', 2)} filed #2")))
        self.assertNotIn("#213", text)
        _, text, _ = found_of(found_pull(214, body_with("Same", "Same"),
                                         triaged(f"{token('Same', 1)} filed #1", f"{token('Same', 1)} filed #1")))
        self.assertIn(f"ambiguous: 2 disposition lines bind to it (key `", text)
        self.assertIn(f"- token: `{token('Same', 1)}`", text)
        self.assertIn(f"- token: `{token('Same', 2)}`", text)
        self.assertEqual(text.count("untriaged: no disposition line binds to it"), 1, text)
        _, text, _ = found_of(found_pull(215, body_with("Same", "Same"),
                                         triaged(f"{token('Same', 1)} filed #1", f"{token('Same', 2)} filed #2", f"{token('Same', 3)} filed #3")))
        self.assertNotIn("untriaged", text)
        self.assertIn('occurrence 3 of "Same", filed #3', text)

    def test_two_comments_are_read_together_and_two_lines_for_one_candidate_are_ambiguous(self):
        _, text, _ = found_of(found_pull(216, body_with("Alpha"), triaged(f"{token('Alpha')} filed #1"),
                                         triaged(f"{token('Alpha')} not work: a note")))
        self.assertIn("ambiguous: 2 disposition lines bind to it", text)

    def test_a_forced_display_key_collision_clears_nothing_more(self):
        class Same:
            def __init__(self, data=b""):
                pass

            def hexdigest(self):
                return "0" * 64
        with mock.patch("hashlib.sha256", Same):
            _, text, _ = found_of(found_pull(217, body_with("Alpha", "Beta"), triaged(f"{token('Alpha')} filed #1")))
            self.assertNotIn("): Alpha", text)
            self.assertIn("untriaged: no disposition line binds to it (key `00000000`): Beta\n", text)
            _, text, _ = found_of(found_pull(218, body_with("Alpha, edited"), triaged(f"{token('Alpha')} filed #1")))
            self.assertIn("untriaged: no disposition line binds to it (key `00000000`): Alpha, edited\n", text)
            self.assertIn('orphan disposition line', text)

    def test_each_malformed_line_binds_to_nothing_and_is_named(self):
        good = token("Alpha-")                 # 6 bytes, "QWxwaGEt"
        short = token("Alph")[:-3] + ".1"      # "QWxwaA" less its last character: no valid length
        shorter = token("Alpha")[:-3] + ".1"   # "QWxwaGE" less its last character: bits left over
        padded = base64.urlsafe_b64encode(b"Alpha").decode() + ".1"   # keeps "="
        loose = "QWxwaGF.1"                    # decodes to "Alpha" but is not what "Alpha" encodes to
        malformed = {
            "its token is not valid base64url": [short, padded, "Alpha filed", "!!!.1"],
            "its token does not decode to UTF-8": [base64.urlsafe_b64encode(b"\xff\xfe\xfd").decode() + ".1"],
            "its token is not the canonical encoding of its own text": [loose, shorter],
            "its token decodes to text that is not in normalized form": [token("Alpha  two"), token(" Alpha"), token("e\u0301")],
            "its occurrence is not a positive integer": [token("Alpha", 0), token("Alpha", "01"), token("Alpha", "x")],
            "its verb is unknown": [token("Alpha") + " done #1", token("Alpha")],
            "`#n` is not a number": [token("Alpha") + " filed #abc", token("Alpha") + " existing 12", token("Alpha") + " filed"],
            "its reason is empty": [token("Alpha") + " not work:", token("Alpha") + " not work:   "],
        }
        self.assertEqual(good, "QWxwaGEt.1")
        for reason, rows in malformed.items():
            for row in rows:
                with self.subTest(reason=reason, row=row):
                    line = row if " " in row else row + (" filed #1" if reason != "its verb is unknown" else "")
                    code, text, _ = found_of(found_pull(220, body_with("Alpha"), triaged(line)))
                    self.assertEqual(code, 0)
                    self.assertIn("untriaged: no disposition line binds to it", text)
                    self.assertIn(f"malformed disposition line ({reason}); it binds to nothing: {line.strip()}", text)

    def test_markdown_and_non_ascii_text_round_trips_through_the_token(self):
        raw = "Use `a|b` in #12,\tcaf\u00e9  twice"
        text_normalized = "Use `a|b` in #12, caf\u00e9 twice"
        _, text, _ = found_of(found_pull(221, body_with(raw)))
        self.assertIn(f"): {text_normalized}\n    - token: `{token(text_normalized)}`", text)
        _, text, _ = found_of(found_pull(221, body_with(raw), triaged(f"{token(text_normalized)} filed #3")))
        self.assertNotIn("#221", text)
        decomposed = found_pull(222, body_with("cafe\u0301"), triaged(f"{token('caf\u00e9')} filed #3"))
        self.assertNotIn("#222", found_of(decomposed)[1])

    def test_one_of_three_bound_leaves_the_other_two_listed_one_by_one(self):
        _, text, _ = found_of(found_pull(223, body_with("Alpha", "Beta", "Gamma"), triaged(f"{token('Beta')} filed #1")))
        self.assertIn("): Alpha\n", text)
        self.assertIn("): Gamma\n", text)
        self.assertNotIn("): Beta", text)
        self.assertNotRegex(text, r"[0-9] of [0-9]")

    def test_a_disposition_from_an_outside_account_clears_nothing(self):
        outsider = triaged(f"{token('Alpha')} filed #1", association="NONE")
        _, text, _ = found_of(found_pull(224, body_with("Alpha"), outsider))
        self.assertIn("): Alpha\n", text)
        bot = triaged(f"{token('Alpha')} filed #1", association="NONE", kind="Bot")
        self.assertNotIn("#225", found_of(found_pull(225, body_with("Alpha"), bot))[1])

    def test_a_comment_that_does_not_start_with_the_marker_and_a_footer_are_not_dispositions(self):
        late = comment("Some words first", "Found and left: triaged", f"{token('Alpha')} filed #1")
        self.assertIn("): Alpha\n", found_of(found_pull(226, body_with("Alpha"), late))[1])
        footed = triaged(f"- {token('Alpha')} filed #1", "", "---", "_Generated by [Claude Code](https://claude.ai/code)_")
        _, text, _ = found_of(found_pull(227, body_with("Alpha"), footed))
        self.assertNotIn("#227", text)
        self.assertIn("0 malformed and 0 orphan disposition lines", text)


class FoundAndLeftCompletenessTests(unittest.TestCase):
    def assert_incomplete(self, text, reason):
        status = next(line for line in text.splitlines() if line.startswith("Status: "))
        self.assertTrue(status.startswith("Status: incomplete or unverified: "), status)
        self.assertIn(reason, status)
        self.assertIn(SEARCH_LINK, text)

    def test_a_search_that_reports_more_than_it_returns_is_incomplete(self):
        pulls = [found_pull(1000 + index, "## Found and left\n\n- none\n") for index in range(1000)]
        code, text, _ = found_of(*pulls, found_reported=1200)
        self.assertEqual(code, 0)
        self.assert_incomplete(text, "the search reports 1200 results and 1000 were received")

    def test_a_search_that_returns_exactly_the_cap_is_never_complete(self):
        pulls = [found_pull(1000 + index, "## Found and left\n\n- none\n") for index in range(1000)]
        code, text, _ = found_of(*pulls)
        self.assertEqual(code, 0)
        self.assert_incomplete(text, "at or above the 1000 results one search can return")
        self.assertNotIn("were received", text)

    def test_a_further_page_left_unread_is_incomplete(self):
        pulls = [found_pull(300 + index, body_with("Alpha")) for index in range(60)]
        code, text, _ = found_of(*pulls, found_stops_at=50)
        self.assertEqual(code, 0)
        self.assert_incomplete(text, "page 2 of the search could not be read")
        self.assertIn("[#349 ", text)
        _, text, _ = found_of(*pulls[:10], found_page_info=False)
        self.assert_incomplete(text, "page information is missing")

    def test_an_unreadable_search_is_named_and_does_not_fail_the_run(self):
        fake = FakeGitHub(found="HTTP 403: Resource not accessible by integration")
        code, report = run_report(fake, REVIEW_ISSUE="66")
        self.assertEqual(code, 0, report)
        self.assert_incomplete(found_text(report), "page 1 of the search could not be read (gh api graphql exit 1: HTTP 403")
        self.assertNotIn("::error::", report)

    def test_a_null_entry_and_a_null_body_are_body_unreadable_and_never_no_section(self):
        blank = found_pull(230, None, title="Blank")
        code, text, _ = found_of(None, blank, found_pull(231, body_with("Alpha")))
        self.assertEqual(code, 0)
        self.assert_incomplete(text, "1 entries of the search came back empty (body unreadable, pull request unknown)")
        self.assert_incomplete(text, "1 pull requests could not be read (body unreadable)")
        self.assertIn("- [#230 Blank](https://github.com/owner/repo/pull/230): body unreadable", text)
        self.assertIn("not read in full: https://github.com/owner/repo/pull/230", text)
        self.assertNotIn("no section (", text)
        self.assertIn("0 have no section", text)

    def test_comments_not_read_to_the_last_page_clear_nothing(self):
        line = triaged(f"{token('Alpha')} filed #1")
        for name, entry in {"a further page": found_pull(232, body_with("Alpha", "Beta"), line, more=True),
                            "150 reported, fewer received": found_pull(232, body_with("Alpha", "Beta"), line, total=150)}.items():
            with self.subTest(name):
                code, text, _ = found_of(entry)
                self.assertEqual(code, 0)
                self.assertIn("dispositions not fully read (key `", text)
                self.assertEqual(text.count("dispositions not fully read"), 2, text)
                self.assert_incomplete(text, "the comments of 1 pull requests with candidates were not read to the last page")
                self.assertIn("not read in full: https://github.com/owner/repo/pull/232", text)

    def test_a_search_and_comments_read_in_full_below_the_cap_are_complete(self):
        pulls = [found_pull(400 + index, body_with("Alpha"), triaged(f"{token('Alpha')} filed #1")) for index in range(120)]
        code, text, fake = found_of(*pulls, found_pull(599, body_with("Beta")))
        self.assertEqual(code, 0)
        self.assertIn("Status: complete.", text)
        self.assertNotIn("Manual path", text)
        self.assertIn("121 pull requests merged since the cutover were read; 1 hold 1 candidates not cleared", text)
        self.assertEqual(len([call for call in fake.calls if call[:3] == ["gh", "api", "graphql"] and "--slurp" not in call]), 3)


class FoundAndLeftOutputTests(unittest.TestCase):
    def run_with(self, *pulls, **options):
        fake = FakeGitHub(found=list(pulls), **options)
        code, log = run_report(fake, REVIEW_ISSUE="66")
        return code, log, fake, (fake.comments[0][1] if fake.comments else None)

    def test_a_report_under_both_bounds_is_written_whole_to_all_three(self):
        code, log, fake, posted = self.run_with(found_pull(240, body_with("Alpha")))
        self.assertEqual(code, 0)
        self.assertEqual(fake.summary, posted + "\n")
        self.assertEqual(log, posted + "\n")
        self.assertIn(f"- token: `{token('Alpha')}`", posted)
        self.assertEqual(fake.events, ["report in the log", "comment attempted"])

    def test_an_oversized_candidate_is_listed_without_its_token(self):
        big = "\u00e9" * 2000   # 4,000 bytes of text, a token of more than 4,000 bytes
        code, log, fake, posted = self.run_with(found_pull(241, body_with(big, "Alpha"), title="Big"))
        self.assertEqual(code, 0)
        line = next(row for row in posted.splitlines() if "oversized" in row)
        self.assertIn("oversized candidate of [#241 Big](https://github.com/owner/repo/pull/241), position 1 in the section, "
                      "4000 bytes of normalized text, token not printed: " + "\u00e9" * 200 + " [cut]", line)
        self.assertTrue(line.endswith("\u00e9" * 200 + " [cut]"))
        for output in (posted, fake.summary, log):
            self.assertNotIn(token(big)[:16], output)
            self.assertIn(f"- token: `{token('Alpha')}`", output)
        self.assertIn("https://github.com/owner/repo/pull/241 position 1 (4000 bytes):\n" + big, log)
        self.assertNotIn(big, posted)
        cleared = found_pull(242, body_with(big), triaged(f"{token(big)} not work: a note"))
        self.assertNotIn("#242", self.run_with(cleared)[3])

    def test_a_report_under_the_bound_in_characters_and_over_it_in_bytes_is_reduced(self):
        pulls = [found_pull(250 + index, body_with("\u00e9" * 900), title=f"Wide {index}") for index in range(15)]
        code, log, fake, posted = self.run_with(*pulls)
        self.assertEqual(code, 0)
        self.assertLess(len(log), 60000)
        self.assertGreater(len(log.encode("utf-8")), 60000)
        self.assertLessEqual(len(posted.encode("utf-8")), 60000)
        self.assertIn("Reduced form:", posted)
        self.assertIn("An omitted line is not cleared", posted)
        self.assertIn(RUN_LINK, posted)
        self.assertIn("15 hold 15 candidates not cleared", posted)
        for index in range(15):
            self.assertIn(f"- [#{250 + index} Wide {index}](https://github.com/owner/repo/pull/{250 + index}): 1 candidates not cleared", posted)
        self.assertNotIn("- token:", posted)
        self.assertNotIn(token("\u00e9" * 900)[:16], posted)
        self.assertIn(token("\u00e9" * 900), log)
        self.assertIn("## Triage", posted)
        self.assertNotIn("Reduced form:", fake.summary)

    def test_enough_pull_requests_give_the_compact_fallback(self):
        pulls = [found_pull(1000 + index, body_with("Alpha"), title="A change with a long enough title to fill the line") for index in range(600)]
        code, log, fake, posted = self.run_with(*pulls)
        self.assertEqual(code, 0)
        self.assertLessEqual(len(posted.encode("utf-8")), 60000)
        self.assertIn("Compact form: candidate details are omitted and are in the run log: " + RUN_LINK, posted)
        self.assertIn("Omitted lines are not cleared", posted)
        self.assertIn(SEARCH_LINK, posted)
        self.assertIn("600 hold 600 candidates not cleared", posted)
        self.assertIn("Status: complete.", posted)
        self.assertNotIn("#1000", posted)
        self.assertIn(f"- token: `{token('Alpha')}`", log)

    def test_a_summary_over_its_bound_is_reduced_and_names_the_log(self):
        pulls = [found_pull(1000 + index, body_with(*[f"Finding {line} " + "x" * 2500 for line in range(8)])) for index in range(40)]
        code, log, fake, posted = self.run_with(*pulls)
        self.assertEqual(code, 0)
        self.assertGreater(len(log.encode("utf-8")), 1000000)
        self.assertLessEqual(len(fake.summary.encode("utf-8")), 1000000)
        self.assertIn("Reduced form:", fake.summary)
        self.assertIn("An omitted line is not cleared", fake.summary)
        self.assertTrue(fake.summary.endswith("The full report is in the run log.\n"))
        self.assertNotIn("upload", fake.summary + log)

    def test_a_failed_post_leaves_the_report_in_the_log_and_prints_one_error_line(self):
        code, log, fake, posted = self.run_with(found_pull(260, body_with("Alpha")), comment_fails=True)
        self.assertEqual(code, 1)
        self.assertIsNone(posted)
        self.assertEqual(fake.events, ["report in the log", "comment attempted"])
        self.assertIn(f"- token: `{token('Alpha')}`", log)
        errors = [line for line in log.splitlines() if line.startswith("::error::")]
        self.assertEqual(len(errors), 1, errors)
        self.assertIn("could not be posted on issue 66 (gh issue comment exit 1: HTTP 422: Body is too long)", errors[0])
        self.assertIn(RUN_LINK, errors[0])
        self.assertNotIn("Traceback", log)

    def test_no_form_says_an_omitted_line_was_triaged(self):
        pulls = [found_pull(1000 + index, body_with("Alpha"), title="A change with a long enough title to fill the line") for index in range(600)]
        for posted in (self.run_with(*pulls)[3], self.run_with(*pulls[:22], found_pull(9, body_with("y" * 2900 * 20)))[3]):
            self.assertIn(NOT_CLEARED, posted)
            self.assertNotRegex(posted, r"(?i)\b(all|every) (lines?|candidates?) (are|is|were) (triaged|cleared)")


if __name__ == "__main__":
    unittest.main()
