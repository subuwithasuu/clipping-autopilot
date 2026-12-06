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
    return ("LESSONS FROM REFERENCE REELS (imitate the mechanism, never the content):\n" + "\n".join(out)) if out else ""
