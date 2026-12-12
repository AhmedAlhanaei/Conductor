# ADR 0014: Shared-context kit lives in this repository with placeholders

- Status: Accepted (the owner's decision of 2026-12-02: put the kit in
  this public repository with placeholders instead of real links and ids)
- Date: 2026-12-02
- Deciders: repository owner
- Task record: 175
- Amends: none
- Roles: drafted with the shared-context kit; recorded here so the decision
  sits with the other ADRs

## Context

The assistant fleet needs one operating guide, a memory policy, and a first
set of shared skills (video-script, shot-list-approval-gate,
coverage-ledger-check, desk-packet-format). A private knowledge base is the
source of truth for knowledge. GitHub is the source of the files. The owner
publishes to the knowledge base after a merge.

This repository is public, is a template, and `AGENTS.md` sets "Data
classification: public". The guide would otherwise name assistant ids,
private knowledge-base URLs, Drive folder ids, private repository names,
personal names, assistant display names, and business or client names.
Those values must not appear in git. Platform setup guidance also says not
to put personal guidance in a shared code repository.

The repo-root `skills/` folder already ships three template skills
(`record-review`, `task-start`, `task-finish`). The fleet skills are
different work and must not be mixed into that folder. ADRs run through
0013, so this decision is 0014.

## Decision

1. **Home.** The source of the shared-context kit lives in this repository
   under `fleet-context/`, with one ADR at `docs/adr/0014-shared-context-kit.md`.
2. **Placeholders and generic names.** Every private identifier in the
   GitHub copy is a named placeholder of the form `{{UPPER_SNAKE_NAME}}`.
   Private identifiers include assistant or agent UUIDs, knowledge-base
   page or database URLs and ids, Google Drive folder or file ids and
   links, email addresses, phone numbers, messaging-channel ids, private
   repository names, client names, personal names, and personal facts
   about the owner. Assistant display names, business or client or
   community names, social handles, hardware names, and city or time-zone
   identifiers also stay out of git. This copy uses generic role names
   instead. A denylist kept outside the repository is the check.
3. **The knowledge base is authoritative.** Real values are filled only in
   the knowledge-base copies of the guide and the skills, when those pages
   are published after a merge. An assistant that reads the repository copy
   must look up the knowledge-base version and use the values there. It
   must not guess, and it must not fill placeholders from memory or from
   another file in git.
4. **Who may edit.** Change the GitHub source by pull request, with
   placeholders kept. The owner merges. Then the owner (or an assistant
   the owner tells, in that assistant's own chat) publishes to the
   knowledge base and fills the placeholders there. Do not edit the
   knowledge-base copy by hand as the routine path, and do not put real
   values back into git.
5. **Fleet skills stay under `fleet-context/skills/`.** They follow the same
   `SKILL.md` layout as the template skills, and they are uploaded to the
   knowledge base from that folder. They are not added to the repo-root
   `skills/` folder.

## Not decided here

- The wording of each assistant's pointer line, and the trims for the
  pilot roles, which still need the owner's yes in each assistant's own
  chat.
- The brand-voice skill, which waits on the owner's input.
- Which role owns the weekly audit of the guide, skills and memories.

## Consequences

- The public template stays publishable. A clone of this repository sees
  the structure and the rules, not the fleet's private identifiers.
- Filling a placeholder incorrectly, or committing a real or identifying
  value, is a stop condition: revert or redact before merge.
- After publish, the guide's own URL, the memory policy URL, and the
  memories and skills locations are written only on the knowledge-base
  side.
