"""Bind Blender 3D objects (assets/obj3d, scripts/blender/factory.py) to the beats of an edit plan: keyword/noun in the beat text -> object; numbers -> coin/tower; otherwise a rotating fallback.
bind(segments) mutates the beat dicts into {"type": "obj3d", "object": name, "text": ...}. OBJ3D=off disables. Returns how many beats got an object."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FALLBACK = ["bulb", "gear", "globe", "brain", "rocket", "trophy", "chart", "shield"]


def bind(segments: list[dict]) -> tuple[int, int]:
    f = ROOT / "assets" / "obj3d" / "index.json"
    if os.environ.get("OBJ3D") == "off" or not f.exists():
        return 0, 0
    kw = json.loads(f.read_text())["keywords"]
    have = {p.stem for p in (ROOT / "assets" / "obj3d").glob("*.png")}
    used, n, tot, fb = [], 0, 0, 0
    for s in segments:
        b = s.get("beat")
        if not b:
            continue
        tot += 1
        txt = " ".join(str(b.get(k) or "") for k in ("text", "kicker", "prefix", "suffix"))
        words = re.findall(r"[a-z]+", txt.lower())
        cand = [kw[w] for w in words if w in kw and kw[w] in have]
        if str(b.get("prefix") or "").strip() in ("$", "€", "£") or "$" in txt:
            cand = ["coin"] + cand
        if b.get("type") == "stat" and b.get("value") is not None and 1800 <= float(b["value"]) <= 2100:
            cand = ["clock"]                   # a year, not a bulb
        if b.get("type") == "stat" and not cand:
            cand = ["tower"]
        pick = next((c for c in cand if c not in used[-2:]), None)
        if pick is None:
            pick = next((c for c in FALLBACK if c in have and c not in used[-3:]), None)
            fb += 1
        if pick is None:
            continue
        used.append(pick); n += 1
        label = txt.strip()
        if b.get("type") == "stat" and b.get("value") is not None:
            from hf_panel import fmt_value
            label = f"{fmt_value(b.get('value'), b.get('prefix'), b.get('suffix'))} {b.get('text') or ''}".strip()
        sec = {"coin": "arrow", "tower": "arrow", "chip": "chart", "rocket": "tower", "bulb": "question", "brain": "bulb"}.get(pick) or next((c for c in ("arrow", "gear", "chart", "shield") if c in have and c != pick), None)
        b.clear(); b.update({"type": "obj3d", "object": pick, "object2": sec if sec in have else None, "text": label[:60]})
    return n, tot
