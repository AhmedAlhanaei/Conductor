#!/usr/bin/env python3
"""Validate a video-script/0.1 file: JSON Schema + cross-field rules.
Usage: .venv/bin/python validate.py FILE.json   (exit 1 on errors; warnings do not fail)"""
import sys, json, re, pathlib
import jsonschema
from vs_common import *

STAGES = ["Script", "Coached", "Fact-checked", "Approved", "Voiced", "Stills", "Rough cut", "Final"]

def validate(doc):
    errs, warns = [], []
    schema = json.load(open(pathlib.Path(__file__).with_name("video-script.schema.json")))
    for e in jsonschema.Draft202012Validator(schema).iter_errors(doc):
        errs.append("schema: /" + "/".join(map(str, e.absolute_path)) + ": " + e.message[:160])
    if errs:
        return errs, warns
    meta, ch, scenes = doc["meta"], doc["channel"], doc["scenes"]
    ids = [s["id"] for s in scenes]
    if len(set(ids)) != len(ids): errs.append("R1 scene ids must be unique")
    if ids != sorted(ids): errs.append("R1 scene ids must be in ascending order")
    ranges, total_words = word_ranges(doc)

    # R2 opening line
    first = scenes[0].get("say", "")
    if ch.get("opening_line") and not first.strip().startswith(ch["opening_line"]):
        errs.append(f"R2 first scene must start with the channel opening line «{ch['opening_line']}»")
    # R3 length +-10% (120 wpm Arabic, 150 wpm English)
    wpm = 120 if meta["lang"] == "ar" else 150
    target = meta["target_seconds"] / 60 * wpm
    n = sum(count_words(s.get("say", "")) for s in scenes)
    if not (0.9 * target <= n <= 1.1 * target):
        errs.append(f"R3 narration is {n} words; target {target:.0f} (+-10% = {0.9*target:.0f}-{1.1*target:.0f})")
    if meta.get("example"):
        warns.append("meta.example=true: example content, not for production")

    cap = ch.get("runway_cap_usd")
    runway_total = 0.0
    for s in scenes:
        sid, show, say = s["id"], s["show"], s.get("say", "")
        st, t = s.get("status", {}), show["type"]
        nw = len(words(say))
        # R4 silent scenes need a hold
        if not say.strip() and "hold_ms" not in s:
            errs.append(f"R4 {sid}: silent scene needs hold_ms")
        if say.strip() and "hold_ms" in s:
            warns.append(f"R4 {sid}: hold_ms ignored because the scene has narration")
        if s.get("min_ms") and s.get("max_ms") and s["min_ms"] > s["max_ms"]:
            errs.append(f"R4 {sid}: min_ms > max_ms")
        # R5 briefs for generated visuals
        if t in ("still", "broll"):
            b = show.get("brief", "")
            if not b.strip(): errs.append(f"R5 {sid}: {t} needs an English brief")
            if ARABIC.search(b): errs.append(f"R5 {sid}: image/Runway brief must be English with no Arabic text (Arabic text is added in Remotion)")
            if re.search(r"\b(caption|subtitle|lettering|slogan)\b", b, re.I) and not re.search(r"\bno (readable )?text\b", b, re.I):
                warns.append(f"R5 {sid}: brief mentions text-like words; images must be textless")
            if not re.search(r"\bno (readable )?text\b|no face|textless", b, re.I):
                warns.append(f"R5 {sid}: add 'no readable text' to the brief")
        elif t in ("diagram", "footage") and not show.get("brief", "").strip():
            errs.append(f"R5 {sid}: {t} needs a brief")
        # R6 Runway
        if t == "broll":
            rw = show.get("runway")
            if not rw: errs.append(f"R6 {sid}: broll needs show.runway {{seconds, est_usd}}")
            else:
                runway_total += rw.get("cost_usd", rw["est_usd"])
            if not cap: errs.append(f"R6 {sid}: this channel has no Runway cap (null/0), so broll is not allowed")
            if st.get("clip", "todo") != "todo" or show.get("assets", {}).get("clip"):
                if st.get("still") != "approved" or not show.get("assets", {}).get("still"):
                    errs.append(f"R7 {sid}: Runway clip started/exists but the still is not approved with a file ref")
        elif "runway" in show:
            errs.append(f"R6 {sid}: show.runway only allowed on broll scenes")
        if st.get("clip") == "approved" and st.get("still") != "approved":
            errs.append(f"R7 {sid}: clip approved before still")
        # R8 AI label
        if t in ("still", "broll") and s.get("ai_label") is False:
            errs.append(f"R8 {sid}: generated still/broll must be AI-labelled per channel policy; remove ai_label:false or ask the owner")
        # R9 digits
        for field, val in [("say", say)] + [("text", x if isinstance(x, str) else x["t"]) for x in s.get("text", [])]:
            if EASTERN_DIGITS.search(val): errs.append(f"R9 {sid}: Eastern/Persian digits in {field}; use 0-9")
        # R10 cue indexes
        for x in s.get("text", []):
            if isinstance(x, dict) and x.get("at", 0) >= max(nw, 1):
                errs.append(f"R10 {sid}: text cue at={x['at']} is beyond the {nw} words of this scene")
        for x in s.get("sfx", []):
            if x.get("at", 0) >= max(nw, 1): errs.append(f"R10 {sid}: sfx cue beyond scene words")
        # R11 sources / facts
        if re.search(r"[0-9]", say) and not s.get("src"):
            warns.append(f"R11 {sid}: narration has numbers but no src; Fact Checker will ask")
        for n_ in s.get("src", []):
            if n_ not in [x["n"] for x in meta.get("sources", [])]:
                errs.append(f"R11 {sid}: src {n_} not in meta.sources")
    if first_tr := scenes[0].get("transition"):
        if first_tr != "cut": warns.append("R12 s01 transition ignored (nothing before it)")
    # R6 cap
    if runway_total and cap is not None and runway_total > cap:
        errs.append(f"R6 Runway total ${runway_total:.2f} exceeds channel cap ${cap:.2f}")
    # R13 music refs
    m = doc.get("music", {})
    for k in ("from_scene", "to_scene"):
        if m.get(k) and m[k] not in ids: errs.append(f"R13 music.{k} {m[k]} is not a scene id")
    # R14 voice timings + gating
    v = doc.get("voice")
    if v and v.get("words_ms"):
        w = v["words_ms"]
        if len(w) != total_words:
            errs.append(f"R14 voice.words_ms has {len(w)} entries but the script has {total_words} words")
        prev = 0
        for i, (a, b) in enumerate(w):
            if b < a or a < prev: errs.append(f"R14 words_ms[{i}] out of order"); break
            prev = a
        if any(s.get("status", {}).get("fact") not in ("pass", None) for s in scenes):
            errs.append("R15 voice timings exist but a scene is not fact:pass; voice must come after the Fact Checker")
        if meta.get("stage") in ("Script", "Coached", "Fact-checked"):
            warns.append("R15 voice timings present but meta.stage is still " + meta["stage"] + " (Approved comes first)")
    # R16 channel aspect/composition consistency
    comp = doc.get("composition", {})
    if "width" in comp and (comp["width"], comp["height"]) != ASPECT[ch["aspect"]]:
        errs.append("R16 composition width/height do not match channel aspect (derive.py sets them; do not hand-type)")
    return errs, warns

if __name__ == "__main__":
    doc = load(sys.argv[1])
    errs, warns = validate(doc)
    for w in warns: print("WARN ", w)
    for e in errs: print("ERROR", e)
    print(f"{len(errs)} error(s), {len(warns)} warning(s)")
    sys.exit(1 if errs else 0)
