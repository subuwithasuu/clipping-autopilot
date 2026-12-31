#!/usr/bin/env python3
"""Joins a state/*.json that two machines changed: merge_state.py BASE OURS THEIRS, called by git (.gitattributes, scripts/pull.sh), result into OURS.
Line by line, git broke the queues or dropped an entry. Here what either side added, changed or removed counts, lists entry by entry.
Both changed the same value: THEIRS, which is the machine that pulls."""
import copy
import json
import sys
from pathlib import Path

GONE = object()


def join(base, a, b):
    if a == b or b == base:
        return a
    if a == base:
        return b
    if isinstance(a, dict) and isinstance(b, dict):
        base = base if isinstance(base, dict) else {}
        both = {k: join(base.get(k, GONE), a.get(k, GONE), b.get(k, GONE)) for k in [*a, *(k for k in b if k not in a)]}
        return {k: v for k, v in both.items() if v is not GONE}
    if isinstance(a, list) and isinstance(b, list):
        for key in (lambda x: x["id"], lambda x: json.dumps(x, sort_keys=True)):
            try:
                sides = [{key(x): x for x in side} for side in (base if isinstance(base, list) else [], a, b)]
            except (TypeError, KeyError):
                continue
            if len(sides[1]) == len(a) and len(sides[2]) == len(b):         # else two entries share a key: do not fold them into one
                return list(join(*sides).values())
    return a if b is GONE else b


def read(path):
    try:
        return json.loads(Path(path).read_text())
    except ValueError:
        return GONE


def keep(path, was, mine):
    """For a program that works for minutes: write back only what it changed itself. was = the file as it read it. What others put in since then stays.
    Returns what to give as was the next time."""
    now = read(path) if Path(path).exists() else GONE
    Path(path).write_text(json.dumps(join(was, mine, mine if now is GONE else now), indent=1, ensure_ascii=False))
    return copy.deepcopy(mine)


if __name__ == "__main__":
    out = join(*map(read, sys.argv[1:4]))
    if out is GONE:
        sys.exit(1)
    Path(sys.argv[2]).write_text(json.dumps(out, indent=1, ensure_ascii=False))
