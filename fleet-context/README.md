# Shared-context kit (placeholders only)

A generic, reusable template for a fleet of assistants. **The knowledge-base copy is authoritative.** This repository is public, so this folder holds only a template. Real assistant ids, knowledge-base URLs, Drive ids, private repository names, personal names, assistant display names, and business or client names never belong here.

## Placeholders

Private values are replaced by named placeholders of the form `{{UPPER_SNAKE_NAME}}`. Examples:

- `{{BOT_ID_COMMUNITY_BRIEFER}}` — an assistant or agent id
- `{{KB_URL_PRODUCTIONS}}` — a knowledge-base page or database URL
- `{{DRIVE_FOLDER_PRODUCTIONS}}` — a Drive folder id
- `{{KB_URL_OPERATING_GUIDE}}` — this guide's own knowledge-base URL, filled when published
- `{{PRIVATE_REPO_MEDIA}}` — a private repository name
- `{{OWNER_TIMEZONE}}` — the owner's local time zone, filled only in the knowledge-base copy

Rules:

- Real values live only in the knowledge-base copies of the operating guide and the skills, never in this repository.
- An assistant reading this repository copy must look up the knowledge-base version of the guide and of any skill it follows, and use the values there. Do not guess, and do not fill placeholders from memory or from another source in git.
- When publishing to the knowledge base, replace every `{{...}}` with the real value. When changing the source later, keep placeholders in git and change real values only in the knowledge base.
- This copy uses generic role names, not assistant display names.

## Layout in this repository

```
fleet-context/
  README.md                       this file
  agent-operating-guide.md        publish to the knowledge base as the operating guide (fill placeholders there)
  memory-policy.md                publish to the knowledge base next to the guide
  pointer-line.md                 not published; a template the owner may apply assistant by assistant after merge
  rule-matrix.md                  evidence for the guide (can stay repository-only)
  todo/brand-voice.md             open item
  skills/
    video-script/                 SKILL.md, scripts/, references/
    two-approval-video-gate/SKILL.md
    coverage-ledger-check/SKILL.md
    desk-packet-format/SKILL.md
docs/adr/0014-shared-context-kit.md   the knowledge base is authoritative; this repository holds the placeholder source
```

Fleet skills stay under `fleet-context/skills/`. They are not added to the repository-root `skills/` folder, which already holds the template's coding-workflow skills. Skill folders follow `skills/<name>/SKILL.md` and the Agent Skills format, so they upload to the knowledge base unchanged once placeholders are filled. A skill name may use only lowercase letters, digits and hyphens.

## Files in this kit

| File | What it is |
|---|---|
| `agent-operating-guide.md` | The one page every assistant reads first: where things live, shared rules, approval rules, a role directory with front doors, how to use memories and skills, preferences and exclusions, version history. This copy uses placeholders for ids and links, and generic role names. |
| `memory-policy.md` | What assistants may save to shared memories and what they must never save; the owner's explicit say-so required; search first; a role signature as the first body line; verify; forget; weekly review. |
| `pointer-line.md` | A proposed sentence each assistant can receive, plus example trims for three pilot roles. |
| `rule-matrix.md` | Which roles already state which rule, with counts. Role names here are generic. |
| `skills/video-script/` | video-script/0.1 file format, writer and reader rules, validation rules R1-R16. Includes `validate.py`, `derive.py`, `vs_common.py`, the schema and a worked example. |
| `skills/two-approval-video-gate/SKILL.md` | Two approvals before a final video: Approval 1 is the shot list (script, visuals and motion) on the productions row; Approval 2 is all the stills as one numbered set; re-approval for changed shots or a changed set; a stills request carries the row link, the Approval 1 date and the exact prompt. Replaces the single shot-list gate. |
| `skills/coverage-ledger-check/SKILL.md` | The coverage-ledger check used by research desks before presenting a story as new. |
| `skills/desk-packet-format/SKILL.md` | The ranked desk-packet format used by the research desks. |
| `todo/brand-voice.md` | Stub: a brand-voice skill is not written; it waits on the owner's input. |
| `docs/adr/0014-shared-context-kit.md` | ADR: the kit lives in this public repository with placeholders; the knowledge base holds the real values. |

## After merge (out of scope for the pull request)

1. The owner publishes the operating guide and skills to the private knowledge base and fills every `{{...}}` placeholder there only.
2. Leave the git copy on placeholders.
3. The owner may then add the pointer line to assistants, one at a time, in each assistant's own chat. Suggested pilot order: image desk, video producer, community briefer. Roll out further only after the pilots.
4. A weekly audit of the guide, skills and memories is optional and is owned by a role the owner names.

## Uncertain, or deliberate choices

1. **Home is this public repository, with placeholders.** A private-repository option was considered and not taken. This copy must stay public-safe.
2. **The pointer line is softer than "it wins over anything except the owner's direct words".** Assistants share one knowledge-base connection, so a write to the guide could otherwise change the whole fleet. The draft says the guide adds rules but never overrides an assistant's own job, Never list or approval rules. A stronger wording is in `pointer-line.md` if the owner wants it.
3. **Memories need the owner's say-so.** Assistants may propose a memory and save only after a yes in that chat.
4. **A role signature goes in the body, not the title,** so assistants can find and merge one topic page.
5. **Skill name** `video-script` (dots are not allowed in skill names). The worked example file is `references/example.60s.json`.
6. **A platform "daily loop" that harvests memories is not adopted,** because it conflicts with the rule that the owner chooses what is saved.
7. **Some shared rules are generalised** from habits that only some roles state today (see `rule-matrix.md`). That changes nothing until the owner approves each assistant's instructions.
