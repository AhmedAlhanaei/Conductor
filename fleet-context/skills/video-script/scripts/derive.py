#!/usr/bin/env python3
"""Derive timing + Remotion composition meta from a video-script/0.1 file. Never edits the input.

  derive.py FILE.json                 -> prints human view (estimated times at 120 wpm if no voice.words_ms)
  derive.py FILE.json --simulate      -> same, with SIMULATED word timings (demo only)
  derive.py FILE.json --json OUT      -> writes derived data (composition + per-scene start/end/frames)
  derive.py FILE.json --script-pdf OUT -> writes input JSON for the existing video-script PDF renderer
Time rule: scene n starts where scene n-1 ends. A spoken scene ends at its last word's end + pad_ms (default 250),
stretched to min_ms and never cut below the speech. A silent scene lasts hold_ms. A non-cut transition overlaps
the previous scene by 10 frames; those frames are added to the previous scene's Sequence so audio stays in sync.
"""
import sys, json, argparse
from vs_common import *

def simulate(doc):
    ms, out = 0, []
    for sc in doc["scenes"]:
        for w in words(sc.get("say", "")):
            out.append([ms, ms + 420]); ms += 500
            if w[-1] in ".؟?:،,": ms += 300
        ms += 100
    return out

def derive(doc, sim=False):
    fps = doc.get("composition", {}).get("fps", 30)
    ch = doc["channel"]; w, h = ASPECT[ch["aspect"]]
    ranges, total = word_ranges(doc)
    wm = (doc.get("voice") or {}).get("words_ms")
    basis = "voice" if wm else ("simulated" if sim else "estimate")
    if not wm: wm = simulate(doc) if sim else None
    cursor, rows = 0, []
    for sc, a, b in ranges:
        pad = sc.get("pad_ms", DEFAULT_PAD_MS)
        if b > a:
            if wm:
                vs, ve = wm[a][0], wm[b-1][1]
                end = max(ve + pad, cursor + sc.get("min_ms", 0))
            else:   # estimate: 120 wpm Arabic / 150 wpm English
                per = 500 if doc["meta"]["lang"] == "ar" else 400
                end = max(cursor + (b - a) * per + pad, cursor + sc.get("min_ms", 0))
            if sc.get("max_ms") and end - cursor > sc["max_ms"]:
                end = cursor + sc["max_ms"]; sc = dict(sc); sc["_warn"] = "max_ms cuts into speech"
        else:
            end = cursor + sc["hold_ms"] if "hold_ms" in sc else cursor + sc.get("min_ms", 2000)
        rows.append({"id": sc["id"], "start_ms": cursor, "end_ms": end, "words": [a, b], "warn": sc.get("_warn")})
        cursor = end
    f = lambda ms: round(ms * fps / 1000)
    scenes = doc["scenes"]
    for i, r in enumerate(rows):
        r["start_frame"], r["end_frame"] = f(r["start_ms"]), f(r["end_ms"])
        nxt = scenes[i + 1].get("transition", "cut") if i + 1 < len(rows) else "cut"
        r["sequence_frames"] = r["end_frame"] - r["start_frame"] + (TRANSITION_FRAMES if nxt != "cut" else 0)
        sh = scenes[i]["show"]
        if sh["type"] == "broll" and sh.get("runway"):
            gap = (r["end_ms"] - r["start_ms"]) / 1000 - sh["runway"]["seconds"]
            if gap > 1.5: r["warn"] = f"clip is {gap:.1f}s shorter than scene: hold last frame, slow-mo, or split"
    total_frames = sum(r["sequence_frames"] for r in rows) - sum(TRANSITION_FRAMES for s in scenes[1:] if s.get("transition", "cut") != "cut")
    labelled = [s["id"] for s in scenes if s["show"]["type"] in ("still", "broll") and s.get("ai_label", True) or s.get("ai_label")]
    rw = sum(s["show"].get("runway", {}).get("cost_usd", s["show"].get("runway", {}).get("est_usd", 0)) for s in scenes)
    return {
      "timing_basis": basis,
      "composition": {"id": doc.get("composition", {}).get("id", doc["meta"]["id"]), "fps": fps, "width": w, "height": h, "durationInFrames": total_frames},
      "seconds": round(total_frames / fps, 1),
      "ai_label_needed": bool(labelled), "ai_label_scenes": labelled,
      "runway_total_usd": round(rw, 2), "runway_cap_usd": ch.get("runway_cap_usd"),
      "words": total, "scenes": rows}

def human_view(doc, d):
    def mmss(ms): return f"{ms/1000:.1f}"
    lines = ["| Scene | Time (s, %s) | What is said | What is seen | On-screen text | Flags |" % d["timing_basis"], "|---|---|---|---|---|---|"]
    for sc, r in zip(doc["scenes"], d["scenes"]):
        sh = sc["show"]
        texts = " / ".join((x if isinstance(x, str) else x["t"]) for x in sc.get("text", []))
        flags = []
        if sh["type"] in ("still", "broll") and sc.get("ai_label", True): flags.append("AI label")
        if sh["type"] == "broll": flags.append(f"Runway ${sh['runway']['est_usd']:.2f}")
        if r.get("warn"): flags.append("WARN: " + r["warn"])
        lines.append(f"| {sc['id']} | {mmss(r['start_ms'])}-{mmss(r['end_ms'])} | {sc.get('say') or '(silent)'} | **{sh['type']}**: {sh.get('brief','')} | {texts} | {', '.join(flags)} |")
    return "\n".join(lines)

def to_script_pdf(doc, d):
    """Map to the existing video-script PDF renderer input."""
    m = doc["meta"]
    return {"doc_type": "video_script", "brand": "example_channel", "lang": m["lang"], "direction": "rtl" if m["lang"] == "ar" else "ltr",
      "date": "YYYY-MM-DD (set by the community briefer)", "title": m["title"], "why_it_matters": m.get("why_it_matters", ""),
      "sources": m["sources"], "tested_by_owner": m.get("tested_by_owner", False), "duration": f"حوالي {round(d['seconds'])} ثانية",
      "narration": " ".join(s["say"] for s in doc["scenes"] if s.get("say")),
      "shots": [{"time": f"{r['start_ms']/1000:.0f}–{r['end_ms']/1000:.0f}", "shot": s["show"].get("brief", ""),
                 "on_screen_text": "\n".join(x if isinstance(x, str) else x["t"] for x in s.get("text", [])),
                 "narration": s.get("say", "")} for s, r in zip(doc["scenes"], d["scenes"])]}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--simulate", action="store_true")
    ap.add_argument("--json"); ap.add_argument("--script-pdf"); a = ap.parse_args()
    doc = load(a.file); d = derive(doc, a.simulate)
    if a.json: json.dump(d, open(a.json, "w", encoding="utf8"), ensure_ascii=False, indent=2)
    if a.script_pdf: json.dump(to_script_pdf(doc, d), open(a.script_pdf, "w", encoding="utf8"), ensure_ascii=False, indent=2)
    print(f"{d['timing_basis']} timing: {d['seconds']}s = {d['composition']['durationInFrames']} frames @ {d['composition']['fps']}fps, "
          f"{d['composition']['width']}x{d['composition']['height']}; words {d['words']}; Runway ${d['runway_total_usd']} / cap {d['runway_cap_usd']}; AI-label scenes {d['ai_label_scenes']}")
    print(human_view(doc, d))
