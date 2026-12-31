#!/usr/bin/env python3
"""The reel builder: whole frames, captions on the reel's clock, numbers and sentences kept together, words outside a cut left out, every order file of ours complete and true to its brand's rules."""
import sys
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import recipe_reel as B  # noqa: E402

shots = [{"src": "v", "in": 10, "out": 12, "say": True}, {"src": "v", "in": 30, "out": 33, "speed": 1.5}, {"src": "w", "in": 5, "out": 6.01}]
assert B.lengths(shots) == [(0, 2), (2, 4), (4, 4 + 30 / 30)], B.lengths(shots)
ws = B.joined([("for", 10.1, 10.3), ("$50", 10.3, 10.6), (",000.", 10.6, 10.9), ("Let's", 11.0, 11.2), ("go", 11.2, 11.4), ("boxable", 11.5, 11.9), ("And", 11.97, 12.2), ("late", 12.5, 12.8)])
assert ws[1] == ("$50,000.", 10.3, 10.9)
caps = B.spoken(shots, {"v": ws})
assert [c["text"] for c in caps] == ["for $50,000", "Let's go BOXABL"], caps
assert abs(caps[0]["at"] - .1) < 1e-6 and caps[0]["until"] <= caps[1]["at"] < 2 and caps[1]["until"] <= 2
over = B.spoken([{"src": "v", "in": 0, "out": 5}], {"v": ws}, [{"src": "v", "in": 10, "out": 11, "at": 3}])
assert [round(c["at"], 2) for c in over] == [3.1], over
s = {"in": 10, "out": 12}
assert B.steady(s, []) == s and B.steady(s, [1.0]) == s and B.steady(s, [.2]) == {"in": 10.24, "out": 12.24} and B.steady(s, [1.8]) == {"in": 9.76, "out": 11.76} and B.steady(s | {"say": True}, [.2])["in"] == 10
w = B.Words({"headline": ["a *b*"], "notes": [{"at": 1, "until": 2, "text": "x"}], "clock": [[0, 0], [2, 120]], "clock_hold": .5}, [])
assert w.state(0) == w.state(.01) and w.state(.5) != w.state(1.0) and w.clock(1) == "01:00" and w.clock(2.4) == "02:00" and w.clock(3) == ""
assert B.words_img("a", 60).width < B.words_img("a *b*", 60).width and B.fit("x" * 80, 90, 900).width <= 905

for f in sorted((R / "campaigns").glob("*/reels/*.yaml")):
    o, rule = yaml.safe_load(f.read_text()), yaml.safe_load((f.parent.parent / "rules.yaml").read_text())
    text, sec, clip = f"{o['title']} {o['caption']}", B.lengths(o["shots"])[-1][1], rule.get("clip", {})
    assert o["id"] == f.stem and o["campaign"] == f.parent.parent.name and len(o["title"]) <= 95, f.name
    assert all(m.lower() in o["caption"].lower() for m in clip.get("required_mentions", []) + clip.get("required_hashtags", [])), (f.name, "a mention is missing")
    assert clip.get("min_seconds", 5) <= sec <= clip.get("max_seconds", 60), (f.name, sec)
    assert "kanye" not in text.lower() and all(s["out"] > s["in"] for s in o["shots"]) and o.get("headline"), f.name
print("PROVEN")
