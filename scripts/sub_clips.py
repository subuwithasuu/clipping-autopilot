#!/usr/bin/env python3
"""Orders for scripts/recipe_reel.py from a brand's own 16:9 films: picture in the middle cut to the person of every scene, headline above, the words big and in time.
Two kinds: subtitles burned in (the picture is cut above them, their text is shown big) or spoken English (say: true, captions word by word from state/words).
  python scripts/sub_clips.py campaigns/psyopanime/clips.yaml            -> campaigns/<c>/reels/ID.yaml
  python scripts/sub_clips.py campaigns/psyopanime/clips.yaml --look OUT   also OUT_1.jpg ...: one row per clip, a picture per scene, to check the cut before building
Needs <work>/subs.json {film: [[from, to, text]]} and <work>/scenes.json {film: [[from, to, x of the face or of what stands out, is a face]]}.
clips.yaml: campaign, work, films (folder), logo {file, wide}, tail (end of every caption), frame (see FRAME), say, always (a line that stays under the picture); clips: [{id, film, parts: [[from, to], ...], headline: [a, b], title, caption, logo, drop: [texts left out], fix: {text: better}, x: {second: x of that scene, or [x, zoom, y]}, ask: question over the last three seconds}]"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FRAME = {"tall": 1350, "top": 330, "clean": [140, 811], "brand": 285}      # picture 4:5; the clean part of the 1080 rows: under the black bar, above the old subtitles; the film's own logo ends at column 285
RUDE = {"fuck": "f##k", "shit": "sh#t", "shitting": "sh#tting", "goddamn": "goddamn"}


def lines(t: str, most: int = 24) -> list[str]:
    """One or two lines of about the same length."""
    if len(t) <= most:
        return [t]
    w = t.split(); k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))), default=0)
    return [" ".join(w[:k]), " ".join(w[k:])] if k else [t]


def clean(t: str) -> str:
    t = t.replace("‹", "").replace("›", "").replace("<", "").replace(">", "").replace("|", "I").strip()
    return " ".join(next((w.lower().replace(r, c) if w.lower() != w.upper() else w for r, c in RUDE.items() if w.lower().strip(".,!?'") == r), w) for w in t.split())


def order(c: dict, d: dict, subs: dict, scenes: dict) -> dict:
    f, at, shots, voice, notes = c["film"], 0.0, [], [], []; F = FRAME | (d.get("frame") or {}) | (c.get("frame") or {}); TALL, TOP, CLEAN, BRAND = F["tall"], F["top"], F["clean"], F["brand"]; WIDE = (CLEAN[1] - CLEAN[0]) * 1080 / TALL
    src = next(str(p.relative_to(ROOT)) for p in (ROOT / d["films"]).iterdir() if p.stem.replace(" ", "_") == f)
    for a, b in c["parts"]:
        voice.append({"src": src, "in": a, "out": b, "at": round(at, 2)} | ({} if d.get("say") else {"mute_words": True})); own = c.get("x", {})
        part = [(max(a, s), min(b, e), x) for s, e, x, _ in scenes[f] if min(b, e) - max(a, s) > .05]; first, edge = len(shots), a
        for k, (_, e, x) in enumerate(part):                                     # no hole between two scenes: the sound runs on, the picture must be as long
            e = b if k == len(part) - 1 else e; x, zoom, y = (x, 1, None) if not isinstance(x := next((v for q, v in own.items() if edge - .02 <= float(q) < e), x), list) else x
            if len(shots) > first and e - edge < .4:                              # a flash of a few frames keeps the window of the scene before
                shots[-1]["out"] = round(e, 3); edge = e; continue
            high = (CLEAN[1] - CLEAN[0]) / zoom; wide = WIDE / zoom; left = min(1920 - wide, max(BRAND, x * 1920 - wide / 2))
            shots.append({"src": src, "in": round(edge, 3), "out": round(e, 3), "zoom": round(1080 / high, 4), "x": round(left / (1920 - wide), 4), "y": round((CLEAN[0] + (CLEAN[1] - CLEAN[0] - high) * (y or 0)) / (1080 - high), 4), "sync": True}); edge = e
        for s, e, t in subs.get(f, []):
            if s < a - .4 or s > b - .35 or t in c.get("drop", []):
                continue
            t = clean(c.get("fix", {}).get(t, t)); ls = lines(t); y = c.get("sub_y", TOP + TALL - 210)
            notes += [{"at": round(at + max(0, s - a), 2), "until": round(at + min(b, e) - a, 2), "text": l, "y": y + k * 82 - (41 if len(ls) == 2 else 0), "size": 66} for k, l in enumerate(ls)]
        at += b - a
    if c.get("ask"):
        notes.append({"at": round(at - 3.2, 2), "until": round(at, 2), "text": c["ask"], "y": TOP + TALL - (295 if d.get("say") else 370), "size": 78})
    notes += c.get("notes", []) + ([{"at": 0, "until": round(at, 2), **d["always"]}] if d.get("always") else []); logo = (d.get("logo") or {}) | (c.get("logo") or {})
    return {"id": c["id"], "campaign": d["campaign"], "title": c["title"], "caption": f"{c['caption']}\n\n{d['tail']}", "headline": c["headline"], "plain": True, "tall": TALL, "pic_y": TOP, "head_y": F.get("head_y", 195), "caps_y": TOP + TALL - 190,
            **({"logo": {"file": logo["file"], "wide": logo["wide"], "x": 40 + logo["wide"] / 2, "y": TOP + 30 + logo["wide"] * logo.get("high", .6) / 2}} if logo else {}), "shots": shots, "voice": voice, "notes": notes}


def look(orders: list[dict], out: str, per: int = 14) -> None:
    """One row per clip: pictures evenly over the clip, cut as they will be."""
    with tempfile.TemporaryDirectory() as t:
        rows = []
        for n, o in enumerate(orders):
            total = sum(s["out"] - s["in"] for s in o["shots"]); pics = []
            for k in range(per):
                want = (k + .5) * total / per
                for s in o["shots"]:
                    if want < s["out"] - s["in"]:
                        break
                    want -= s["out"] - s["in"]
                p = f"{t}/{n:03d}_{k:02d}.png"; high = 1080 / s["zoom"]; wide = high * 1080 / o["tall"]
                pics.append(subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-v", "error", "-ss", str(round(s["in"] + want, 2)), "-i", str(ROOT / s["src"]), "-frames:v", "1", "-vf", f"crop={wide:.0f}:{high:.0f}:{s['x'] * (1920 - wide):.0f}:{s['y'] * (1080 - high):.0f},scale=136:{136 * o['tall'] // 1080}", p]))
                if len(pics) % 7 == 0:
                    [q.wait() for q in pics]
            [q.wait() for q in pics]; r = f"{t}/row{n:03d}.png"
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", f"{t}/{n:03d}_%02d.png", "-vf", f"tile={per}x1", "-frames:v", "1", r]); rows.append(r); print(n % 8 + 1, o["id"], f"{total:.1f} s", len(o["shots"]), "scenes", flush=True)
        for k in range(0, len(rows), 8):
            part = [r for r in rows[k:k + 8] if Path(r).exists()]
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", *[x for r in part for x in ("-i", r)], "-filter_complex", f"vstack=inputs={len(part)}" if len(part) > 1 else "null", "-q:v", "4", f"{out}_{k // 8 + 1}.jpg"])


def main() -> None:
    d = yaml.safe_load(Path(sys.argv[1]).read_text()); w = ROOT / d["work"]; subs, scenes = json.loads((w / "subs.json").read_text()), json.loads((w / "scenes.json").read_text())
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None; os = [order(c, d, subs, scenes) for c in d["clips"] if not only or c["id"] in only]
    out = ROOT / "campaigns" / d["campaign"] / "reels"; out.mkdir(exist_ok=True)
    for o in os:
        n = sum(s["out"] - s["in"] for s in o["shots"]); assert 15 <= n <= 90, f"{o['id']}: {n:.1f} s"
        (out / f"{o['id']}.yaml").write_text(yaml.safe_dump(o, sort_keys=False, allow_unicode=True, width=200))
    print(len(os), "orders"); look(os, sys.argv[sys.argv.index("--look") + 1]) if "--look" in sys.argv else None


if __name__ == "__main__":
    main()
