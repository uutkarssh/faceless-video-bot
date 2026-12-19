"""Plan helpers for faceless reels (Fg* blocks).
A reel's builder (see work/<slug>/build.py) calls setup(slug), lists its shots, then build(...):
  -> src/reels/<slug>/editPlan.json   (what Remotion renders; all block times shot-local)
  -> work/<slug>/sfx.json             (the sound recipe the mixer lays over the untouched voice)
Assets live in public/reels/<slug>/ (voice.mp3, transcript.json, img/, vid/, media.json).

Shot = dict(id, block, start, end, bg, cam, glitch, fx, props). Times in props are ABSOLUTE
seconds while authoring; build() snaps shot edges to the frame grid, localises every time key
(<at>/<in>/...At/...In at any depth) to the shot's own start, validates pacing and writes the JSON.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FPS = 30
SLUG = ""
TR: list[dict] = []  # transcript words


def setup(slug: str, fps: int = 30) -> None:
    global SLUG, FPS, TR
    SLUG = slug
    FPS = fps
    TR = json.loads((ROOT / "public" / "reels" / slug / "transcript.json").read_text())["words"]


def words() -> list[dict]:
    return TR


def wtime(text: str, nth: int = 1) -> tuple[float, float]:
    """(start, end) of the nth occurrence of a spoken word (matched loosely: punctuation/case ignored)"""
    import re
    norm = lambda s: re.sub(r"[^\w\u0900-\u097F]", "", s.lower())
    hits = [w for w in TR if norm(w["text"]) == norm(text)]
    if not hits:
        raise KeyError(f"word '{text}' not in transcript")
    w = hits[min(nth, len(hits)) - 1]
    return w["start"], w["end"]


def at(text: str, nth: int = 1, off: float = 0.0) -> float:
    """absolute time a word starts (+ offset) — handy for inAt props"""
    return wtime(text, nth)[0] + off


def endof(text: str, nth: int = 1, off: float = 0.0) -> float:
    return wtime(text, nth)[1] + off


def words_between(t0: float, t1: float, out_of: float = 0.0) -> list[dict]:
    """spoken words with start in [t0, t1), each getting an .at for kinetic text"""
    out = []
    for w in TR:
        if t0 - 0.001 <= w["start"] < t1:
            out.append({"text": w["text"], "at": round(w["start"] + out_of, 3)})
    return out


def shot(sid: str, block: str, a: float, b: float, bg: str = "grid", cam: str = "pushIn",
         glitch: bool = False, fx: list[str] | None = None, **props) -> dict:
    return {"id": sid, "block": block, "start": a, "end": b, "bg": bg, "cam": cam,
            "glitch": glitch, "fx": fx or [], "props": props}


# ----------------------------------------------------------------------------------------------------------------- build

def _is_time_key(k: str) -> bool:
    return k in ("at", "in", "out", "start") or (len(k) > 2 and k[0].islower() and k.endswith(("At", "In")))


def _localize(v, key: str | None, off: float):
    if isinstance(v, (int, float)) and not isinstance(v, bool) and key and _is_time_key(key):
        return round(v - off, 4)
    if isinstance(v, list):
        return [_localize(x, key, off) for x in v]
    if isinstance(v, dict):
        return {k: _localize(x, k, off) for k, x in v.items()}
    return v


def build(slug: str, title: str, dur: float, S: list[dict], music: dict | None = None) -> list[dict]:
    fr = lambda t: round(round(t * FPS) / FPS, 4)  # snap cuts to the frame grid
    segs: list[dict] = []
    for s in S:
        a, b = fr(s["start"]), fr(s["end"])
        assert b - a >= 0.7, f"{s['id']}: shot shorter than 0.7s ({b - a:.2f}s)"
        segs.append({**s, "start": a, "end": b,
                     "props": _localize(s.get("props", {}), None, a),
                     "spoken": " ".join(w["text"] for w in TR if a <= w["start"] < b)})
    # shots must be back to back, first starts at 0, last ends at dur
    prev = 0.0
    for s in segs:
        assert abs(s["start"] - prev) < 0.002, f"{s['id']} starts at {s['start']}, previous ends at {prev}"
        prev = s["end"]
    assert abs(prev - dur) < 0.5, f"shots end at {prev:.2f}s but duration is {dur:.2f}s"

    D = ROOT / "src" / "reels" / slug
    D.mkdir(parents=True, exist_ok=True)
    (D / "editPlan.json").write_text(json.dumps(
        {"meta": {"slug": slug, "title": title, "fps": FPS, "durationSec": dur,
                  "stage": "#05070F", "voice": f"reels/{slug}/voice.mp3"},
         "shots": segs}, indent=1, ensure_ascii=False))
    (ROOT / "work" / slug).mkdir(parents=True, exist_ok=True)
    ev = sfx_recipe(segs)
    (ROOT / "work" / slug / "sfx.json").write_text(json.dumps(
        {"voice": f"public/reels/{slug}/voice.mp3",
         "music": music or {"file": "public/music/bed.wav", "volume": 0.05},
         "sfx": ev}, indent=1))
    cuts = [s["end"] for s in segs[:-1]]
    gaps = [round(b - a, 2) for a, b in zip([0.0] + cuts, cuts + [dur])]
    print(f"wrote {slug}: {len(segs)} shots, {len(ev)} sounds, {dur:.2f}s; cuts every {dur / len(segs):.2f}s avg "
          f"(min {min(gaps):.2f}s max {max(gaps):.2f}s)")
    return segs


# ----------------------------------------------------------------------------------------------------------------- sfx

def sfx_recipe(segs: list[dict]) -> list[dict]:
    """sound recipe from the plan: whoosh on every cut, slams on year/hook hits, ticks on counters,
    pops on list items, glitch sounds on glitch cuts, risers before big reveals, bass hit on the hook."""
    E = "public/sfx/"
    ev: list[dict] = []
    add = lambda f, a, v, why: ev.append({"file": E + f, "at": round(max(0.0, a), 3), "volume": v, "why": why})

    add("bass_hit.wav", 0.02, 0.20, "hook: deep bass hit") if segs[0]["block"] == "FgHookTitle" else None

    for i, s in enumerate(segs):
        p = s.get("props", {})
        a = s["start"]
        if i > 0:
            if s.get("glitch"):
                add("glitch_short.wav", a - 0.02, 0.09, f"glitch cut {s['id']}")
            else:
                add("whoosh_fast.wav", a - 0.08, 0.055, f"cut {s['id']}")

        if s["block"] == "FgHookTitle":
            for w in p.get("words", []):
                add("slam.wav", w["at"] + a - 0.02, 0.13, f"hook word {w['text']}")
                add("whoosh_deep.wav", w["at"] + a - 0.28, 0.08, "word travels in")
        elif s["block"] == "FgYearSlam":
            ya = p.get("at", 0.05) + a
            if ya > 1.1:
                add("rise.wav", ya - 1.25, 0.07, "riser into the year")
            add("slam.wav", ya + 0.26, 0.15, f"year {p.get('year')} lands")
            add("whoosh_deep.wav", ya - 0.05, 0.09, "year travels in")
        elif s["block"] == "FgCountUp":
            f0 = p.get("at", 0.15) + a
            dd = p.get("dur", 1.1)
            for k in range(1, 15):
                add("tick.wav", f0 + dd * (1 - (1 - k / 15) ** (1 / 3)), 0.035, "counter tick")
            add("pop.wav", f0 + dd, 0.07, "count lands")
            if p.get("label"):
                add("whoosh_soft.wav", p.get("labelAt", f0 + dd + 0.3) + a - 0.15, 0.05, "label in")
        elif s["block"] == "FgTimeline":
            add("pen.wav", a + p.get("drawAt", 0.1), 0.05, "rail draws")
            for y in p.get("years", []):
                add("pop.wav", y["at"] + a - 0.02, 0.065, f"year {y['y']} node")
        elif s["block"] == "FgListPops":
            for it in p.get("items", []):
                add("pop.wav", it["at"] + a - 0.03, 0.06, f"item {it['text'][:14]}")
        elif s["block"] == "FgSplit":
            add("swipe.wav", a + p.get("sweepAt", 0.05), 0.07, "divider sweeps")
            for half in ("left", "right"):
                add("pop.wav", p[half]["at"] + a, 0.06, f"{half} side")
        elif s["block"] == "FgMatrix":
            add("glitch_burst.wav", a + p.get("at", 0.2) - 0.05, 0.10, "matrix word slams")
        elif s["block"] == "FgEndCard":
            ca = p.get("ctaAt", 1.0) + a
            add("rise.wav", ca - 1.30, 0.07, "riser into the CTA")
            add("slam.wav", ca, 0.14, "CTA lands")
            for l in p.get("lines", []):
                add("pop.wav", l["at"] + a - 0.02, 0.055, "end line")
        elif s["block"] == "FgPhoto":
            if p.get("caption"):
                add("pop.wav", p["caption"]["at"] + a, 0.055, "caption in")
            if p.get("torn"):
                add("swipe.wav", a + 0.02, 0.06, "torn paper lands")
        elif s["block"] == "FgSVGDraw":
            add("pen.wav", a + p.get("at", 0.1), 0.06, "illustration draws")
            if p.get("caption"):
                add("pop.wav", p.get("captionAt", p.get("at", 0.1) + 0.2) + a, 0.05, "caption in")
        elif s["block"] == "FgKinetic":
            for l in p.get("lines", []):
                if l.get("mode") == "slam":
                    add("slam.wav", l["words"][0]["at"] + a, 0.09, "kinetic slam line")
    ev.sort(key=lambda e: e["at"])
    return ev
