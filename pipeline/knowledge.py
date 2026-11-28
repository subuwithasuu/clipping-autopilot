"""Prompt-sized knowledge for the planner, hook critic and moment picker.

digest() = the DIGEST section of docs/knowledge/viewer-psychology-and-motion.md (research-backed rules)
         + state/insights.md (what the research brain concluded from weeks of trend data, when present).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def digest(max_chars: int = 2500) -> str:
    out = []
    k = ROOT / "docs" / "knowledge" / "viewer-psychology-and-motion.md"
    if k.exists():
        t = k.read_text()
        out.append(t.split("## DIGEST", 1)[-1].split("\n", 1)[-1].strip() if "## DIGEST" in t else "")
    ins = ROOT / "state" / "insights.md"
    if ins.exists():
        out.append("Current insights from trend data:\n" + ins.read_text()[:1200])
    return "\n\n".join(x for x in out if x)[:max_chars]
