"""Reads state/ref_learnings.md (written by scripts/ref_intake.py from every reference reel the owner drops) for the prompts of the picker, the edit
planner and the growth-reel scriptwriter, so each new reference changes future output. Lines look like: `- [hook] (ref-ID) text`.
  ref_learn.read(["hook","psychology"], 1200) -> newest matching lines up to n characters"""
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "state" / "ref_learnings.md"


def read(tags: list[str], n: int = 1200) -> str:
    if not F.exists():
        return ""
    keep = [ln for ln in F.read_text().splitlines() if any(ln.startswith(f"- [{t}]") for t in tags)]
    out, size = [], 0
    for ln in reversed(keep):                       # newest first
        if size + len(ln) > n:
            break
        out.append(ln); size += len(ln) + 1
    base = ("LESSONS FROM REFERENCE REELS (imitate the mechanism, never the content):\n" + "\n".join(out)) if out else ""
    return base + playbook()


def playbook(n: int = 900) -> str:
    """Top rules of state/outlier_playbook.json (scripts/playbook.py, ranked by outlier evidence): every consumer of read() gets them."""
    import json
    import os
    if os.environ.get("PLAYBOOK_OFF"):
        return ""                       # same-script A/B (scripts/playbook_ab.py)
    f = Path(__file__).resolve().parent.parent / "state" / "outlier_playbook.json"
    try:
        rules = json.loads(f.read_text()).get("rules", [])
    except Exception:  # noqa: BLE001
        rules = []
    try:                                # style bible rules (scripts/style_bible.py) come first
        rules = json.loads(f.with_name("style_bible.json").read_text()).get("rules", []) + rules
    except Exception:  # noqa: BLE001
        pass
    if not rules:
        return ""
    txt = ""
    for r in rules:
        if len(txt) + len(r) > n:
            break
        txt += f"- {r}\n"
    return ("\nOUTLIER PLAYBOOK (rules ranked by evidence from viral animated Shorts; apply them):\n" + txt) if txt else ""
