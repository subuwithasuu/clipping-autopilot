#!/usr/bin/env python3
"""Auction reels: every number on the screen is the number of the clip at that moment, also where the clip runs faster or a part is cut out. No film is built."""
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import price_orders as P  # noqa: E402

P.transcript = lambda src: [("half", 20.2, 20.5), ("off", 20.5, 20.9)]
PRICES = {"fresh1/1": {"card": "Palkia-EX", "app": 491, "sold": 40.0, "bids": [[0, 210], [6, 225], [12, 235], [25, 265.5], [38, 275]]}, "fresh2/2": {"card": "Kyogre", "app": 41.98, "sold": 5.0, "bids": [[0, 83]]}}
base = {"id": "x", "title": "{app}", "caption": "c", "why": "w", "headline": ["a *b* {app}"], "end": "SOLD for {sold}, {gap} off"}

# one card: 2 seconds real, 2 to 18 four times as fast, 18 to 20 left out, the seller speaks, 24 to 39 ten times as fast, the hammer
o = P.order(base | {"form": "race", "cards": [{"src": "fresh1/1", "cut": [[0, 2], [2, 18, 4], [20, 23, 1, "say"], [24, 39, 10], [39, 42]]}]}, PRICES, "c", "#t")
app, bid = o["board"]["boxes"]
assert app["steps"] == [[0, "$491"]] and bid["steps"] == [[0.0, "$210"], [3.0, "$225"], [4.5, "$235"], [9.1, "$265.50"], [10.4, "$275"]], bid
end = o["notes"][-1]; assert end["at"] == 11.5 and end["until"] == 13.5 and end["text"] == "SOLD for $275, $216 off", end
assert o["head_until"] == 6.2 and o["title"] == "$491 #Shorts" and o["headline"] == ["a *b* $491"] and o["shots"][2]["say"] and o["shots"][1]["speed"] == 4 and all(s.get("say") or s["sync"] for s in o["shots"])
# without a cut: the last bids fast, then the hammer. Last place first, and a card with one bid is no fault
o = P.order(base | {"form": "rank", "cards": ["fresh2/2", "fresh1/1"]}, PRICES, "c", "#t")
b = o["board"]["boxes"]; assert [(x["n"], x["name"], x["steps"][-1][1]) for x in b] == [(2, "app $41.98", "$83"), (1, "app $491", "$275")], b
assert b[0]["steps"][0][0] == 0 and b[0]["steps"][-1][0] < b[1]["steps"][0][0] < b[1]["steps"][-1][0] < o["notes"][-1]["at"] < P.lengths(o["shots"])[-1][1]
assert all(q[0] - p[0] > .17 for x in b for p, q in zip(x["steps"], x["steps"][1:])), "numbers that nobody can read"
# the cards add up at every hammer
o = P.order(base | {"form": "total", "box": "your binder", "cards": ["fresh2/2", "fresh1/1"], "end": "{total}"}, PRICES, "c", "#t")
(t,) = o["board"]["boxes"]; assert [x[1] for x in t["steps"]] == ["$0", "$83", "$358"] and t["steps"][2][0] == o["notes"][-1]["at"] and o["notes"][-1]["text"] == "$358" and t["name"] == "your binder", t
o = P.order(base | {"form": "duel", "cards": ["fresh2/2", "fresh1/1"]}, PRICES, "c", "#t"); assert [x["name"] for x in o["board"]["boxes"]] == ["Kyogre", "Palkia-EX"]
# a test: counted from 1, every verdict stands from its hammer to the next one with the numbers of its own card, the headline leaves with the first one
o = P.order(base | {"form": "test", "cards": [{"src": "fresh2/2", "verdict": "off by {gap}"}, {"src": "fresh1/1", "verdict": "off by {gap}"}]}, PRICES, "c", "#t")
n = o["notes"]; assert [b["n"] for b in o["board"]["boxes"]] == [1, 2] and [x["text"] for x in n] == ["off by $41.02", "off by $216", "SOLD for $275, $216 off"] and o["head_until"] == n[0]["at"] and n[0]["until"] == n[1]["at"], n
assert all(x["y"] == 148 for x in n), "text over a card or an app window"
# a live commentary out of the measured bids takes the headline's place after three seconds: nothing in it that the clip does not show, every line long enough to read
talk = lambda form, *cards: P.order(base | {"form": form, "cards": list(cards)}, PRICES | {"up": {"card": "Gengar", "app": 90, "sold": 30.0, "bids": [[0, 20], [10, 25], [20, 95], [25, 120]]}}, "c", "#t")
o = talk("duel", "up", "fresh1/1"); n = o["notes"]; t = [x["text"] for x in n]
assert "SOLD $120 🔨" in t and "now Palkia-EX. the app says $491" in t and t[-1] == "SOLD for $275, $216 off" and o["head_until"] == n[0]["at"] >= 3, n
assert all(b["at"] - a["at"] >= .95 and a["until"] <= b["at"] for a, b in zip(n, n[1:])) and all(x["y"] == 148 for x in n), n
o = talk("race", "up"); t = [x["text"] for x in o["notes"]]; assert any(x in t for x in ("$100 is gone 💸", "over the app price 📈", "+$70 in one bid 😳")) and o["notes"][-1]["text"] == "SOLD for $120, $30 off", t
t = [x["text"] for x in talk("rank", "fresh2/2", "up")["notes"]]; assert "number 1: Gengar" in t and set(t[:-1]) <= {"SOLD $83 🔨", "number 1: Gengar", "$50 is gone 💸", "$100 is gone 💸"}, t
o = P.order(base | {"form": "race", "clock": True, "cards": [{"src": "late", "cut": [[0, 12]]}]}, PRICES | {"late": {"card": "c", "app": 9, "sold": 9.0, "bids": [[0, 5]], "clock": [[0, 9], [6, 3], [7, 2], [8, 1], [9, 0]]}}, "c", "#t")
n = o["notes"][0]; assert n["text"] == "3 seconds left ⏳" and n["at"] == 6 and n["until"] == 7.2, "gone before the clock beside it says something else"
# only heard: no captions, the headline leaves when the commentary starts
o = P.order(base | {"form": "race", "cards": [{"src": "fresh1/1", "cut": [[20, 23, 1, "hear"], [23, 42, 2]]}]}, PRICES, "c", "#t"); assert o["head_until"] == o["notes"][0]["at"] and o["notes"][-1]["at"] == 11.5 and o["shots"][0]["mute_words"]

# the clock as a third box: it ends with the hammer, and no second of it is made up
o = P.order(base | {"form": "race", "clock": True, "cards": [{"src": "fresh1/3", "cut": [[0, 4, 2], [4, 7]]}]}, PRICES | {"fresh1/3": {"card": "c", "app": 4954, "sold": 5.0, "bids": [[0, 940]], "clock": [[0, 3], [2, 2], [3, 1], [4.2, 0]]}}, "c", "#t")
assert o["board"]["boxes"][2] == {"name": "time left", "steps": [[0.0, "0:03"], [1.0, "0:02"], [1.5, "0:01"], [2.2, "0:00"], [3.0, "SOLD"]]}, o["board"]["boxes"][2]

# the reader: the card before is left out, a number that is gone at once was misread, cents are never a bid, the app's own price is the left one under its name
import price_read as Q  # noqa: E402
def pic(t, bid, sold=False, app="$491", name="Palkia-EX: 100/101"):
    return {"t": t, "r": [{"s": "WHATPRICE", "x": .25, "y": .78}, {"s": name, "x": .25, "y": .73}, {"s": app, "x": .12, "y": .82}, {"s": "$335", "x": .45, "y": .82}, {"s": f"US${bid}", "x": .8, "y": .78}] + ([{"s": "Sold", "x": .8, "y": .84}] if sold else [])}
rows = [pic(0, "620", True, "$5", "Voltorb: 1/2"), pic(.25, "620", True, "$5", "Voltorb: 1/2"), *[pic(.5 + k / 4, "210") for k in range(4)], pic(1.5, "9,210"), *[pic(1.75 + k / 4, "1,225") for k in range(3)], pic(2.5, "617.55"), pic(2.75, "1,225", True), pic(3, "1,225", True)]
assert Q.auction(rows) == {"card": "Palkia-EX", "app": 491.0, "sold": 2.75, "bids": [[.5, 210], [1.75, 1225]]}, Q.auction(rows)
for k, d in enumerate(rows[2:-2]): d["r"].append({"s": f"+1s 00:0{3 - k // 4}", "x": .76, "y": .84})
assert Q.auction(rows)["clock"] == [[.5, 3], [1.5, 2], [2.5, 1]], Q.auction(rows)
assert Q.auction(rows[:2])["bids"] == [[0, 620]] and Q.auction([pic(0, "5"), pic(.25, "5")]) == {}
print("PROVEN")
