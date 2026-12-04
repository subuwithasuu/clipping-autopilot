"""Live learning for custom beats: state/beat_weights.json is written weekly by scripts/learn.py.
active_custom_beats() = library minus retired beats; hint() = prompt line that favours winners and, ~10% of the time, forces one new beat (exploration)."""
from __future__ import annotations

import json
import random
from pathlib import Path

from hf_panel import custom_beats

W = Path(__file__).resolve().parent.parent / "state" / "beat_weights.json"
EXPLORE_P, NEW_USES = 0.10, 3


def _w() -> dict:
    try:
        return json.loads(W.read_text())
    except Exception:  # noqa: BLE001
        return {}


def active_custom_beats() -> dict:
    w = _w()
    return {k: v for k, v in custom_beats().items() if not w.get(k, {}).get("retired")}


def hint() -> str:
    w, act = _w(), active_custom_beats()
    best = sorted((k for k in act if w.get(k, {}).get("w", 1) > 1.15), key=lambda k: -w[k]["w"])[:3]
    fresh = [k for k in act if w.get(k, {}).get("uses", 0) < NEW_USES]
    out = ""
    if best:
        out += f"\nBeat types that earned the most views so far (prefer them when they fit): {', '.join(best)}."
    if fresh and random.random() < EXPLORE_P:
        out += f"\nExperiment: use the new beat type '{random.choice(fresh)}' once in this clip, wherever it fits best."
    return out
