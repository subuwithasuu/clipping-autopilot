"""Conductor: ONE shared file (state/brain.json) every stage reads and writes, so the stages talk to each other.
Each stage appends {at, stage, result, next_action}; the next stage reads `last(stage)` / `open_actions(for_stage)` and picks the action up.
Stages: trend -> style -> produce -> publish -> early_signals -> diagnose (review3) -> rule (review_rules/learnings) -> mix -> produce ...
  from brain import log, last, open_actions ; log("produce", "made 2 clips", next_action="early_signals: measure at 6-24 h", to="early_signals")"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

F = Path(__file__).resolve().parent.parent / "state" / "brain.json"
KEEP = 200


def _load() -> dict:
    return json.loads(F.read_text()) if F.exists() else {"log": [], "weights": {}}


def log(stage: str, result: str, next_action: str = "", to: str = "") -> None:
    b = _load()
    b["log"].append({"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "stage": stage, "result": result[:300],
                     "next_action": next_action[:300], "to": to, "done": not next_action})
    b["log"] = b["log"][-KEEP:]
    F.write_text(json.dumps(b, indent=1))


def last(stage: str) -> dict | None:
    return next((e for e in reversed(_load()["log"]) if e["stage"] == stage), None)


def open_actions(to: str) -> list[dict]:
    return [e for e in _load()["log"] if e.get("to") == to and not e.get("done")]


def close(stage_to: str, by: str = "") -> None:
    """The receiving stage marks everything addressed to it as handled."""
    b = _load()
    for e in b["log"]:
        if e.get("to") == stage_to:
            if not e.get("done"):
                e["closed_by"] = by or "unknown"
            e["done"] = True
    F.write_text(json.dumps(b, indent=1))


def weights() -> dict:
    return _load().get("weights", {})


def set_weights(w: dict) -> None:
    b = _load(); b["weights"] = w; F.write_text(json.dumps(b, indent=1))


if __name__ == "__main__":      # python scripts/brain.py  -> last result per stage + open actions
    seen = {}
    for e in _load()["log"]:
        seen[e["stage"]] = e
    for st, e in seen.items():
        print(f"{st:14} {e['at']}  {e['result'][:70]}  -> {e['to'] or '-'}{'' if e['done'] else ' (open)'}")
