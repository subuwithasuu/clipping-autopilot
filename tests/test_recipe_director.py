#!/usr/bin/env python3
"""The automatic director believes nothing: invented quotes, invented numbers, weak first pictures, burned-in text and forbidden words are refused; the owner's answer is read right and nobody else's counts."""
import json
import os
import sys
import tempfile
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "scripts"), str(R / "pipeline")]
import owner_yes as Y  # noqa: E402
import recipe_director as D  # noqa: E402

shots = {"f": [{"n": 0, "a": 0, "b": 4, "what": "crane drops a house", "x": .5, "strong": 8, "text": False}, {"n": 1, "a": 4, "b": 9, "what": "man talks", "x": .4, "strong": 4, "text": False}, {"n": 2, "a": 9, "b": 12, "what": "title", "x": .5, "strong": 7, "text": True}, {"n": 3, "a": 12, "b": 20, "what": "bed", "x": .5, "strong": 5, "text": False}]}
words = {"f": [("This", 4.5, 4.7), ("house", 4.7, 5.0), ("costs", 5.0, 5.3), ("$50,000.", 5.3, 6.0)]}
shot = lambda n, sec=2.5, **k: {"film": "f", "n": n, "skip": 0, "seconds": sec, "speed": 1, "quote": "", "fx": "whoosh", "note": ""} | k
m = {"name": "Rent is Dead!", "winner": "abc", "why_people_stop": "w", "headline": ["I stopped", "paying *RENT* 😭"], "title": "I stopped paying rent 😭 #house", "caption": "Would you?", "whole_house_view": False,
     "shots": [shot(0), shot(1, quote="this house costs $50,000"), shot(3, 4), shot(3, 3, skip=4, note="bedroom ✅"), shot(0, 3)], "chat": [{"shot": 0, "who": "them", "text": "rent is up $700"}, {"shot": 3, "who": "me", "text": "bye"}], "turn_shot": 2, "music": "phonk"}
rule = {"clip": {"min_seconds": 10, "max_seconds": 60, "required_mentions": ["@boxabl"], "required_hashtags": ["#home"]}}
cfg = {"rules": "", "facts": [], "must_show": "house", "never": r"\bstock\b"}
make = lambda **k: D.dress(D.order_of(m | k, "boxabl", shots, words), rule["clip"])
bad = lambda o, old=(): D.problems(o, rule, cfg, shots, words, list(old))
o = make()
assert bad(o) == [], bad(o)
assert o["id"] == "boxabl-rent-is-dead" and o["title"] == "I stopped paying rent 😭 @boxabl #Shorts" and o["caption"] == "Would you? @boxabl\n\n#home"
assert o["shots"][1]["in"] == 4.44 and o["shots"][1]["out"] == 6.14 and o["bubbles"][0]["until"] == o["music"]["turn"] and o["notes"][0]["text"] == "bedroom ✅"
assert D.two_lines(["House built in under *1 HOUR?* ⏱️"]) == ["House built in", "under *1 HOUR?* ⏱️"] and D.two_lines(["I stopped", "paying *RENT*"]) == ["I stopped", "paying *RENT*"] and D.two_lines(["They dropped a *WHOLE HOUSE* right here"]) == ["They dropped a *WHOLE*", "*HOUSE* right here"]
try:
    make(shots=[*m["shots"], shot(1, quote="this house is free")]); raise SystemExit("an invented quote went through")
except ValueError:
    pass
for k, word in (({"headline": ["Only *$9,999*"]}, "9,999"), ({"shots": [shot(1), *m["shots"]]}, "weak"), ({"shots": [*m["shots"], shot(2)]}, "burned"), ({"title": "best stock tip"}, "forbidden"), ({"headline": ["no key word"]}, "key"), ({"shots": m["shots"][:2]}, "seconds")):
    assert any(word in b for b in bad(make(**k))), (word, bad(make(**k)))
assert any("before" in b for b in bad(o, ["I stopped paying RENT"]))
heard = []
def asked(extra):
    heard.append(extra); return [m] if extra else [m | {"shots": m["shots"][:2]}, m | {"shots": [shot(1, quote="invented words here")]}]
def attempt(x):
    try:
        o = make(**x); return o["id"], "; ".join(bad(o))
    except ValueError as e:
        return "", str(e)
assert D.repair(asked, attempt, 1, 10) == ["boxabl-rent-is-dead"] and len(heard) == 2, heard           # too short at first: the faults go back, the second order is good
assert "really on screen: 2.5, 1.7" in heard[1] and "nobody says this" in heard[1] and "at least 12 seconds" in heard[1], heard[1]
assert D.repair(lambda extra: [m | {"shots": m["shots"][:2]}], attempt, 1, 10) == []                   # never good: it gives up after three rounds
assert D.good({"stops_the_thumb": 8, "clear_without_sound": 7, "makes_you_feel": 7}) and not D.good({"stops_the_thumb": 8, "clear_without_sound": 7, "makes_you_feel": 7, "text_errors": ["x"]})

v = Y.verdicts
assert v("yes", 2) == {1: (True, ""), 2: (True, "")} and v("Yes 1, 3", 3) == {1: (True, ""), 3: (True, "")}
assert v("yes 1\nno 2 the text is too small", 2) == {1: (True, ""), 2: (False, "the text is too small")}
assert v("no, the text is not good", 1) == {1: (False, "the text is not good")} and v("I will look later, ok?", 1) == {} and v("yes 9", 2) == {}
assert Y.own_words("yes 1\n\nOn Thu, someone wrote:\n> no 2") == "yes 1"
with tempfile.TemporaryDirectory() as t:
    Y.QUEUE, Y.ASKED, said = Path(t) / "q.json", Path(t) / "a.json", []
    Y.gh = lambda *a: said.append(a) or ""
    Y.ASKED.write_text(json.dumps({"7": ["boxabl-a", "boxabl-b"]}))
    def comment(who, text):
        Y.QUEUE.write_text(json.dumps([{"id": i, "campaign": "boxabl", "status": "asked"} for i in ("boxabl-a", "boxabl-b")])); f = Path(t) / "e.json"; f.write_text(json.dumps({"issue": {"number": 7}, "comment": {"user": {"login": who}, "body": text}})); os.environ["GITHUB_EVENT_PATH"] = str(f); Y.answer(); return json.loads(Y.QUEUE.read_text())
    assert all(x["status"] == "asked" for x in comment("stranger", "yes")) and not said
    one = [{"id": "p", "campaign": "parrot-finance", "status": "asked", "channels": ["dealdeskdaily"], "instagram": "posted"}]; Y.apply(one, ["p"], {1: (True, "")})
    assert one[0]["channels"] == ["dealdeskdaily"] and one[0]["instagram"] == "posted" and one[0]["youtube"] == "ready", one      # already on Instagram: never there again; the chosen channel stays
    q = comment(Y.OWNER, "yes 1\nno 2 boring")
    assert q[0]["youtube"] == "ready" and len(q[0]["channels"]) == 1 and q[1]["why_not"] == "boring" and "youtube" not in q[1] and said[-1][:2] == ("issue", "close")
print("PROVEN")
