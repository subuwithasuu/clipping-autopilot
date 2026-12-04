#!/usr/bin/env python3
"""System writes its own lessons: failed GitHub runs + health + postmortems -> free LLM -> new one-line rules in docs/MISTAKES.md.
Dedupes against existing lines. Runs from learn.yml (weekly). Needs gh (GH_TOKEN) and a free-LLM key. Never invents: it only sees real logs."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")
from pick_moments import ask  # noqa: E402

MIST = ROOT / "docs" / "MISTAKES.md"
SCHEMA = {"type": "OBJECT", "properties": {"lessons": {"type": "ARRAY", "items": {"type": "STRING"}}}, "required": ["lessons"]}


def sh(*a) -> str:
    r = subprocess.run(a, capture_output=True, text=True, cwd=ROOT)
    return r.stdout.strip()


def evidence() -> str:
    parts = []
    runs = json.loads(sh("gh", "run", "list", "--status", "failure", "--limit", "6", "--json", "databaseId,workflowName,createdAt") or "[]")
    for r in runs:
        log = sh("gh", "run", "view", str(r["databaseId"]), "--log-failed")
        parts.append(f'FAILED RUN {r["workflowName"]} {r["createdAt"][:10]}:\n' + "\n".join(log.splitlines()[-12:])[:900])
    for f in ("health.json", "metrics_problems.json", "postmortems.json"):
        p = ROOT / "state" / f
        if p.exists():
            parts.append(f"{f}: " + p.read_text()[:900])
    return "\n\n".join(parts)


def main() -> int:
    from google import genai
    import os
    ev = evidence()
    if not ev.strip():
        print("no evidence")
        return 0
    old = MIST.read_text()
    prompt = (f"Existing rules (do not repeat):\n{old[-3000:]}\n\nEvidence of recent real failures:\n{ev}\n\n"
              "Write 0-3 NEW one-line lessons in the form '- YYYY-MM-DD: what went wrong -> rule that prevents a repeat'. "
              "Only from the evidence, only if not already covered, concrete (names, numbers). Empty list if nothing new.")
    out = ask(genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "none")), prompt, SCHEMA)
    new = [l.strip() for l in out.get("lessons", []) if l.strip().startswith("-") and l.strip()[:60] not in old]
    if new:
        MIST.write_text(old.rstrip("\n") + "\n" + "\n".join(new) + "\n")
    print(f"{len(new)} new lesson(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
