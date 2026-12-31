#!/usr/bin/env python3
"""The format study without the internet: only Shorts that beat their own channel count, nothing is watched twice, a dead model costs no recipe, the page for people carries the lines core/research.py reads."""
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "scripts"), str(R / "pipeline")]
import format_study as F  # noqa: E402

now = datetime.now(timezone.utc)
day = lambda n: (now - timedelta(days=n)).strftime("%Y-%m-%dT%H:%M:%SZ")
V = {"a": ("Tiny channel, huge Short", 900_000, "small", 3, "PT20S"), "b": ("Big channel, normal day", 900_000, "big", 3, "PT20S"), "c": ("Long film", 900_000, "small", 3, "PT9M"), "d": ("Kya hai bhai", 900_000, "small", 3, "PT20S"), "e": ("Nobody saw it", 900, "small", 3, "PT20S")}


def yt(kind, **k):
    if kind == "search":
        return {"items": [{"id": {"videoId": i}} for i in V]}
    if kind == "videos":
        return {"items": [{"id": i, "snippet": {"title": V[i][0], "channelId": V[i][2], "publishedAt": day(V[i][3])}, "statistics": {"viewCount": str(V[i][1])}, "contentDetails": {"duration": V[i][4]}} for i in k["id"].split(",")]}
    return {"items": [{"id": i, "statistics": {"subscriberCount": {"small": "1000", "big": "5000000"}[i]}} for i in k["id"].split(",")]}


F.ts.yt = yt
w = F.winners(["x"], 30, 5000)
assert [x["id"] for x in w] == ["a"] and w[0]["times_channel"] == 900 and 250_000 < w[0]["per_day"] < 350_000, w

seen, asked = [], []
F.watch = lambda client, x: seen.append(x["id"]) or {"headline": "h"}
F.recipes = lambda client, name, c, films: asked.append(len(films)) or {"recipes": [{"name": "r", "beats": ["0 s: x"], "headlines": ["h1"], "seconds": [9, 20]}], "avoid": []}
F.instagram = lambda names: []
c = {"youtube": ["x"], "instagram": [], "footage": "", "rules": ""}
one = F.study(None, "boxabl", c, {}, 3)
two = F.study(None, "boxabl", c, one, 3)
assert seen == ["a"] and asked == [1] and two["youtube"][0]["form"] and two["recipes"]["recipes"], (seen, asked)
F.watch, old = (lambda client, x: None), one | {"youtube": [x | {"form": None, "tries": 0} for x in one["youtube"]]}
bad = F.study(None, "boxabl", c, old, 3)
assert bad["youtube"][0]["tries"] == 1 and bad["recipes"] == one["recipes"], "a dead model must not cost the recipes"

text = F.page("boxabl", one)
assert re.search(r"^- 900000 views, 20s: Tiny channel, huge Short https://youtube\.com/shorts/a$", text, re.M) and "## Recipe 1: r" in text, text

# bulk questions stay with the small model: the good ones have only 20 answers a day, those are for writing and judging
import importlib  # noqa: E402
F = importlib.reload(F); used = []; F.time.sleep = lambda s: None
class Dead:
    class models:
        @staticmethod
        def generate_content(model, **k): used.append(model); raise RuntimeError("503")
assert F.ask(Dead, [], {}) is None and set(used) == {"gemini-3.5-flash-lite"} and len(used) >= 4, used
used.clear(); F.ask(Dead, [], {}, best=True); assert used[:3] == ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"], used
print("PROVEN")
