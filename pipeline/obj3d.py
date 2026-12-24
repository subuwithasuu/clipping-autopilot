"""Bind Blender 3D objects (assets/obj3d, scripts/blender/factory.py) to the beats of an edit plan: keyword/noun in the beat text -> object; numbers -> coin/tower; otherwise a rotating fallback.
bind(segments) mutates the beat dicts into {"type": "obj3d", "object": name, "text": ...}. OBJ3D=off disables. Returns how many beats got an object."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCENES = {"city": "market business company city sales startup customer money revenue growth brand", "circuit": "chip tech technology ai silicon processor intel apple nvidia computer",
          "server": "data network internet software online app cloud code", "stage": "win success best you tip lesson secret champion goal", "space": "space rocket global world future starlink orbit satellite",
          "office": "work focus time habit productivity minutes day mind attention", "vault": "bank safe savings vault wealth gold cash invest reinvest interest", "skyline": "night risk fail loss crash bankrupt warning trap mistake danger", "factory": "build production supply manufacturing industry factory machine cost margin"}
FALLBACK = ["bulb", "gear", "globe", "brain", "rocket", "trophy", "chart", "shield"]


def bind(segments: list[dict]) -> tuple[int, int]:
    f = ROOT / "assets" / "obj3d" / "index.json"
    if os.environ.get("OBJ3D") == "off" or not f.exists():
        return 0, 0
    kw = json.loads(f.read_text())["keywords"]
    have = {p.stem for p in (ROOT / "assets" / "obj3d").glob("*.png")}
    used, n, tot, fb, sused = [], 0, 0, 0, []
    hs = {p.name.split("_")[0] for p in (ROOT / "assets" / "scenes").glob("*_far.jpg")}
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
        label = str(b.get("text") or "").strip()
        if b.get("type") == "stat" and b.get("value") is not None:
            from hf_panel import fmt_value
            label = f"{fmt_value(b.get('value'), b.get('prefix'), b.get('suffix'))} {b.get('text') or ''}".strip()
        sec = {"coin": "chart", "tower": "coin", "chip": "gear", "rocket": "globe", "bulb": "question", "brain": "bulb"}.get(pick) or next((c for c in ("gear", "chart", "shield", "trophy", "lock", "globe") if c in have and c != pick and c not in used[-2:]), None)   # no repeating mint arrow
        scn = next((sn for w in words for sn, tg in SCENES.items() if w in tg.split() and sn in hs and sn not in sused[-1:]), None) or next((sn for sn in ["city", "vault", "skyline", "space", "stage", "office", "factory", "server", "circuit"] if sn in hs and sn not in sused[-2:]), None)   # richest scenes first, neon-grid ones last
        sused.append(scn)
        mascot = None
        if "m_wave" in have and (tot % 5) in (2, 4):          # mascot in ~40% of beats, pose by emotion
            neg = {"mistake", "fail", "loss", "lose", "lost", "risk", "wrong", "problem", "cost", "costs", "broke", "bankrupt", "trap", "never"}
            pos = {"win", "best", "success", "double", "triple", "million", "billion", "growth", "profit", "first", "record"}
            mascot = "m_think" if "?" in txt else "m_shrug" if neg & set(words) else "m_cheer" if pos & set(words) or b.get("type") == "stat" else "m_point" if "you" in words else "m_wave"
            if os.environ.get("MASCOT") != "bean" and "h_wave" in have:      # human presenter (Quaternius CC0 posed people) instead of the bean mascot
                mascot = {"m_think": "h_think", "m_shrug": "h_shock", "m_cheer": "h_cheer", "m_point": "h_confident", "m_wave": "h_wave"}[mascot]
        b.clear(); b.update({"type": "obj3d", "scene": scn, "object": pick, "object2": sec if sec in have else None, "mascot": mascot, "text": (label if len(label) <= 38 else label[:38].rsplit(" ", 1)[0])})
    return n, tot
