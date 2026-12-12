---
name: video-script
description: Write, validate, read or fill in a video script as one video-script/0.1 JSON file (meta, channel snapshot, scenes with narration, on-screen text and visual type, later voice timings). Use when an assistant writes a video script for a studio channel, checks one, adds voice timings, requests stills, or builds the composition from it. Not for the A4 PDF layout, script wording advice, or the two approvals before generation and render (see two-approval-video-gate).
license: Internal template. Fill owner details only in the knowledge-base copy.
metadata:
  version: "0.1"
  spec-page: "{{KB_URL_VIDEO_SCRIPT_SPEC}}"
  approved-by-owner: "1 Dec 2026"
---

# Video script file, video-script/0.1

One JSON file travels from script to final render. It keeps the narration, the shot table and the channel rules in one machine-readable shape. The spec page in the knowledge base wins over this copy if they differ. Do not edit the schema; send change ideas to the owner.

## Inputs and tools

- The channel row in the channels database ({{KB_URL_CHANNELS}}): aspect, voice mode, opening line, generation cap, AI-label policy, presets. Read it at the start of every job. If it conflicts with your own instructions, stop and ask the owner.
- Python 3 with `jsonschema`. Scripts in `scripts/`: `validate.py`, `derive.py`, `vs_common.py`, `video-script.schema.json` (keep them in one folder). Worked example: `references/example.60s.json` (example content, not a real episode).
- Run: `python3 scripts/validate.py FILE.json` and `python3 scripts/derive.py FILE.json [--json OUT | --script-pdf OUT]`.
- If Python or the scripts are unavailable, say so, and do not hand-type derived values.

## Shape

```
video-script/0.1
├─ meta         id, title, lang (ar|en), target_seconds, stage, sources[], why_it_matters, links
├─ channel      snapshot of the channels row: aspect, voice_mode, opening_line, runway_cap_usd, ai_label_policy
├─ composition  fps (default 30); width, height, durationInFrames are DERIVED
├─ voice        provider, file, words_ms[[startMs,endMs] per word]   (added at the Voice checkpoint)
├─ music        asset, volume, from_scene, to_scene
└─ scenes[]     id, say, show{type, brief, runway, assets}, text[], transition,
                hold_ms/min_ms/max_ms/pad_ms, sfx[], ai_label, src[], status{fact,still,clip}
```

A scene needs only `id` (`s01`, `s02`, ... in order) and `show.type`.

| `show.type` | Made by | Notes |
|---|---|---|
| `text`, `diagram`, `brand-intro`, `brand-outro` | compositor | Words, charts, step lists, official lockup. Built in code |
| `still` | image desk | Textless generated image. AI label applies |
| `broll` | paid generator, from the scene's approved still | Image-to-video only, under the channel cap, AI label applies |
| `footage` | A provided file | Real capture; hero 3D and motion pieces from the film generator or animation desk arrive here |

## Rules for the writer (community briefer and any script role)

1. Copy the `channel` snapshot from the channels row. Do not retype brand values from memory.
2. One idea per scene. Put the exact narration in `say` and the on-screen text in `text[]`. Never mix them.
3. Never type seconds, frames, width, height or `durationInFrames`. Leave `voice` and `composition` empty at the Script stage. `derive.py` shows an estimate at 120 words per minute (Arabic) or 150 (English).
4. The first scene's `say` starts with the channel opening line. Narration length is within ±10% of the target.
5. `still` and `broll` briefs are English, with no request for text in the picture. Add "no readable text".
6. Use `broll` only when the channel has a generation cap above 0, and keep the sum of `est_usd` under it.
7. Western digits 0-9 only. Right-to-left text reveal is `word`, `line` or `fade`, never per letter. `at` points to a real word of that scene's `say`.
8. Every `src` number exists in `meta.sources`. Narration with numbers and no `src` is a warning: add the source.
9. Run `validate.py` and fix every error before the preview check. Render the A4 PDF from the same file with `derive.py --script-pdf` so narration and shot table never drift apart. The shot-table time rows and the 0-5 s opening stay in the PDF; seconds stay out of the JSON.

## Who writes what

| Stage (productions database) | Role | Writes into the file |
|---|---|---|
| Script, Coached | community briefer | `meta`, `channel`, every scene's `say`, `show`, `text`, `src` |
| Fact-checked | fact checker | `status.fact` per scene (`pass`, `edit`, `fail`); findings name a scene id |
| Approved | the owner | `meta.stage` mirrors the knowledge-base stage. The knowledge base is the source of truth |
| Voiced | video producer | `voice` (word timings), then derived `composition` |
| Stills | image desk via video producer | `show.assets.still`, `status.still`; only after Approval 1 of `two-approval-video-gate` |
| Rough cut | video producer plus a worker | `show.runway.cost_usd`, `show.assets.clip`, `status.clip` |
| Final | video producer | Productions row: Final file, Cost USD, AI-label needed |

## Rules for the producer and other readers

1. At job start run `validate.py`. If it fails, send the errors to the community briefer. Never edit `say` or `text`.
2. After the owner approves the voice take, write one `[startMs, endMs]` per whitespace-separated word of all `say` text into `voice.words_ms`, then run `derive.py`. Never type frames.
3. Before any still or storyboard frame, Approval 1 (the shot list) must be recorded; before any broll, footage or final render, Approval 2 (the numbered stills set) too. See `two-approval-video-gate`.
4. Paid clips: only on `broll`, only from an approved still, only under the channel cap; log `cost_usd` afterwards. Never for on-screen text in a right-to-left language or confidential client material.
5. On-screen text comes only from `text`, rendered in the compositor: `dir=rtl` when the language needs it, brand fonts, whole words, no letter-spacing. The compositor reads the file as input props and sets length from derived metadata.
6. Take the AI-label flag from `derive.py` (true for `still` and `broll`) and log it on the productions row.
7. Link the JSON on the editions row and the productions row (checkpoint links). Raw media goes to Drive, never the knowledge base or GitHub.

## Validation rules (validate.py)

R1 unique ordered scene ids · R2 opening line · R3 length ±10% · R4 silent scenes need `hold_ms` · R5 English textless briefs · R6 paid generation only on broll, under the cap · R7 no clip before an approved still · R8 `still` and `broll` cannot set `ai_label` false · R9 Western digits · R10 `at` cues point at real words, right-to-left reveal never per letter · R11 `src` numbers exist · R13 music scene ids exist · R14 `words_ms` has one entry per word · R15 voice timings only after every scene is `fact: pass` · R16 composition size matches the channel aspect.

## Done when

- `validate.py` exits 0 (warnings are explained), `derive.py` ran, and the JSON is linked on the rows.
- Missing channel row or cap: stop and ask the owner; do not assume defaults. Conflicting sources: the knowledge-base spec wins, then tell the owner.
- This skill grants no permission. Publishing, approval and spending stay with the owner.
