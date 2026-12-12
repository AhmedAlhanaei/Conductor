---
name: two-approval-video-gate
description: The owner's rule that video generation needs two approvals. Approval 1 is the shot list (script, visuals and motion) on the production's row. Approval 2 is all the stills together as one numbered set. Only then is motion or the final video rendered. Use before any image-desk still, storyboard frame, paid clip, film-generator shot or final render for a productions row, when building the shot list, when requesting generation, or when deciding whether a request may proceed. Replaces the single shot-list gate of 2 Dec 2026. Not for thumbnails or social cards, which are not video stills.
license: Internal template. Fill owner details only in the knowledge-base copy.
metadata:
  version: "0.2"
  rule-set-by: "the owner, 3 Dec 2026"
  replaces: "the single shot-list gate, version 0.1"
  wording-source: "video producer and image desk instructions"
---

# Two-approval video gate

**Rule:** video generation needs two approvals from the owner, each given in the producer's chat and recorded on the production's row. Approval 1 is the shot list: script, visuals and motion. Approval 2 is all the stills together as one numbered set. Only after both is motion or the final video rendered. This skill grants no permission by itself: only the owner's own words in that chat approve.

## Who does what

| Role | Assistant | Duty |
|---|---|---|
| Owner of both gates | video producer | Builds the shot list, shows the owner, records Approval 1, requests stills, presents the numbered stills set, records Approval 2, then renders |
| Receivers that must refuse without Approval 1 | image desk (stills, storyboard frames) | Check the request, generate exactly the approved prompt, or send it back |
| Receivers that must refuse until Approval 2 | film generator (generated shots and paid clips), motion studio, compositor final render, any other motion or final-video generator | Render no final video, broll or hero motion until Approval 2 is recorded |
| Spend check (still applies) | film generator | Also asks the owner before every paid render (model, purpose, estimated credits) |

## Inputs

- The production's row in the productions database ({{KB_URL_PRODUCTIONS}}).
- The approved script as a `video-script/0.1` file (see `video-script`), validated.
- The channel row in the channels database for brand kit, aspect and the generation cap.

## Approval 1: the shot list (script, visuals and motion)

Put a table on the productions row, one row per scene of the script JSON, with these columns:

| Column | Content |
|---|---|
| Scene id | `s01`, `s02`, ... from the file |
| Narration | the scene's `say`, verbatim |
| On-screen text | the scene's `text[]`, verbatim |
| Visual type | `text`, `diagram`, `still`, `broll`, `footage`, `brand-intro`, `brand-outro` |
| Exact prompt | the exact image or video prompt that will be generated (English, textless for stills and broll). For non-generated scenes write "not generated" |
| Motion plan | what moves, if anything: still only, image-to-video, film-generator shot, compositor animation, or "none" |
| Tool | one of image desk, paid generator, film generator, compositor only |
| Size | pixels or aspect from the channel |
| Est. credits | estimated credits or USD. Keep the paid-generation total under the channel cap |

Do not change `say` or `text`. If the wording is wrong, send it back to the community briefer.

### Get Approval 1

1. Send the owner the productions row link and the shots in the chat with the producer. Read-through shot by shot: script, visuals and motion.
2. Generate nothing (no image-desk stills, storyboard frames, paid clips, film-generator shots or final render) until the owner approves the list in that chat.
3. Record the Approval 1 date on the row (the owner's local date).
4. After Approval 1, stills and storyboard frames may be generated. The final video may not.
5. If any shot's prompt, tool, motion plan or cost changes after Approval 1, show only the changed shots and wait for a new OK. The unchanged shots stay approved. If a change needs new stills, Approval 2 is done again on the new numbered set.

## Request stills (video producer to image desk)

Every request carries all three: the productions row link, the owner's Approval 1 date, and the exact approved prompt per shot. Add the brand kit and aspect from the channel row.

## Receive a stills request (image desk)

1. Check the row link, the Approval 1 date, and that the prompt in the request equals the approved prompt on the row.
2. If any of the three is missing, or a prompt differs: generate nothing and send it back to the requester to get the owner's OK first. Say exactly what is missing.
3. Otherwise generate exactly the approved prompt. Images are made without text; any text is added later in code. One still per shot, numbered to match the shot table, so the set can be shown together for Approval 2.
4. Save to the production's file folder, add the link to the row's checkpoint links, mark AI-label needed, then report to the requester.

## Approval 2: all stills as one numbered set

1. When every generated still is ready, the video producer shows the owner **all the stills together as one numbered set**, matching the shot table, on or linked from the productions row. Do not send stills one by one for this approval.
2. Generate no final video, no paid broll, no film-generator shot and no compositor final render until the owner approves that set in the producer's chat.
3. Record the Approval 2 date on the row (the owner's local date).
4. If any still is regenerated or the set changes, Approval 2 is repeated for the new numbered set. Unchanged stills may stay, but the set as a whole needs a new OK.
5. Only after Approval 2 may motion and the final video be rendered.

## After Approval 2 (render)

- Paid clips: only on `broll` scenes, from an approved still, never over the channel cap, never with confidential client material. The film generator asks the owner before every render.
- On-screen text in a right-to-left language is added in the compositor, never inside a generated image or video.
- Link every rendered file on the row. The owner publishes everything.

## Not covered

Thumbnails, video covers and social cards for briefs and recaps are not video stills. The image desk makes them on the owner's request without this gate (2-3 options, the owner picks).

## Done when

- The row shows the full shot table, the Approval 1 date, the numbered stills set, the Approval 2 date, and any re-approvals.
- Every generated still matches an approved prompt and is linked on the row.
- The final video is rendered only after both approvals, and is linked on the row.
- If the owner has not given Approval 1, the only output is the shot list and a question to the owner. If the owner has not given Approval 2, the only further output is the numbered stills set and a question to the owner.
