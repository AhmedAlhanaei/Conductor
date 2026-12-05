---
name: shot-list-approval-gate
description: The owner's rule that no image or video is generated for a video production until the owner has approved the full shot list. Use before any image-desk still, paid clip, film-generator shot, or storyboard frame for a productions row, when building the shot list, when requesting generation from the image desk or the film generator, or when deciding whether a request may proceed. Not for thumbnails or social cards, which are not video stills.
license: Internal template. Fill owner details only in the knowledge-base copy.
metadata:
  version: "0.1"
  rule-set-by: "the owner, 2 Dec 2026"
  wording-source: "video producer and image desk instructions"
---

# Shot-list approval gate

**Rule:** before any image or video is generated for a production, the full shot list is on the production's row, the owner has approved it in the producer's chat, and the approval date is recorded. Nothing is generated before that. This skill grants no permission by itself: only the owner's own words in that chat approve.

## Who does what

| Role | Assistant | Duty |
|---|---|---|
| Owner of the gate | video producer | Builds the list, shows the owner, records approval, then sends generation requests |
| Receivers that must refuse without it | image desk (stills, storyboard frames), film generator (generated shots and paid clips) | Check the request, generate exactly the approved prompt, or send it back |
| Also covered | Any other generator | Same gate. The film generator additionally asks the owner before every paid render (model, purpose, estimated credits) |

## Inputs

- The production's row in the productions database ({{KB_URL_PRODUCTIONS}}).
- The approved script as a `video-script/0.1` file (see `video-script`), validated.
- The channel row in the channels database for brand kit, aspect and the generation cap.

## Build the shot list (video producer)

Put a table on the productions row, one row per scene of the script JSON, with these columns:

| Column | Content |
|---|---|
| Scene id | `s01`, `s02`, ... from the file |
| Narration | the scene's `say`, verbatim |
| On-screen text | the scene's `text[]`, verbatim |
| Visual type | `text`, `diagram`, `still`, `broll`, `footage`, `brand-intro`, `brand-outro` |
| Exact prompt | the exact image or video prompt that will be generated (English, textless for stills and broll). For non-generated scenes write "not generated" |
| Tool | one of image desk, paid generator, film generator, compositor only |
| Size | pixels or aspect from the channel |
| Est. credits | estimated credits or USD. Keep the paid-generation total under the channel cap |

Do not change `say` or `text`. If the wording is wrong, send it back to the community briefer.

## Get approval

1. Send the owner the productions row link and the shots in the chat with the producer. Read-through shot by shot: the owner asked to read each shot to be generated.
2. Generate nothing (no image-desk stills, paid clips, or film-generator shots) until the owner approves the list in that chat.
3. Record the approval date on the row (the owner's local date).
4. If any shot's prompt, tool or cost changes after approval, show only the changed shots and wait for a new OK. The unchanged shots stay approved.

## Request generation (video producer to image desk or film generator)

Every request carries all three: the productions row link, the owner's approval date, and the exact approved prompt per shot. Add the brand kit and aspect from the channel row.

## Receive a request (image desk, film generator)

1. Check the row link, the approval date, and that the prompt in the request equals the approved prompt on the row.
2. If any of the three is missing, or a prompt differs: generate nothing and send it back to the requester to get the owner's OK first. Say exactly what is missing.
3. Otherwise generate exactly the approved prompt. Images are made without text; any text is added later in code. One still per shot, numbered to match the shot table.
4. Save to the production's Drive folder, add the link to the row's checkpoint links, mark AI-label needed, then report to the requester.
5. Paid clips: only on `broll` scenes, from an approved still, never over the channel cap, never with confidential client material. The film generator asks the owner before every render.

## Not covered

Thumbnails, video covers and social cards for briefs and recaps are not video stills. The image desk makes them on the owner's request without this gate (2-3 options, the owner picks).

## Done when

- The row shows the full table, the owner's approval date, and any re-approvals for changed shots.
- Every generated file matches an approved prompt and is linked on the row.
- If the owner has not approved, the only output is the shot list and a question to the owner.
