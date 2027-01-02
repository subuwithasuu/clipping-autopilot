#!/usr/bin/env python3
"""Reels out of live auctions: the app's price stands on top, the bids climb. Idea, headline and cuts come from campaigns/<c>/price_reels.yaml; every number comes from campaigns/<c>/prices.yaml, none is typed by hand.
  python scripts/price_orders.py pokemon-clipping [ID ...]     -> campaigns/<c>/reels/ID.yaml, then: python scripts/recipe_reel.py campaigns/<c>/reels/ID.yaml
prices.yaml        fresh1/13: {card: Palkia-EX, app: 491, sold: 56.2, bids: [[0, 210], [1.5, 215], ...]}     seconds in the clip, read from its pictures. Only the auction of the card that is shown: the price of the card before it often stands there first.
price_reels.yaml   - id: pokemon-half-off
                     form: race        race = one card. duel = two cards, which one sells for more. rank = up to five, last place first. test = the same, counted from 1, with a verdict per card. total = the cards add up
                     headline: [two lines]      *word* and one emoji as in every order
                     cards: [{src: fresh1/13, cut: [[0, 1.5], [1.5, 26, 8], [26.3, 30.3, 1, say], [55, 58.2]]}]     [from, to, speed, say]: say = the seller is heard and written where the headline stood, hear = only heard. Without cut: the last bids fast, the hammer in real time
                            name = what stands in the box instead of the app's price, verdict = stands from this hammer to the next one
                     clock: true     a third box counts the seconds that are left (form race, short auctions)
                     end: "SOLD for {sold}. steal? 👇"     {card} {sold} {app} {gap} {bids} {total}: filled in here, in every text; stands from the last hammer to the end
                     title, caption, music and notes as in recipe_reel.py"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from recipe_reel import lengths, spoken, transcript  # noqa: E402

LOOK = {"box": True, "plain": True, "tall": 1520, "pic_y": 400, "head_y": 148, "caps_y": 148}
top = {"y": 148, "size": 86}                                                # everything that is written stands where the headline stood: cards and app windows stay free
money = lambda p: f"${p:,.0f}" if p >= 1 and p == int(p) else f"${p:,.2f}"


def frame(src: str) -> dict:
    """Where card and app window stand: films of a whole phone are tighter and higher than those cut to the stream."""
    return {"zoom": 1.36, "y": .04} if src.startswith("fresh2") else {"y": .62}


def cuts(p: dict, form: str, last: bool) -> list[list]:
    """Without a cut of its own: the last bids fast, then the hammer. The last card stays long enough to read the question."""
    end, first = p["sold"], p["bids"][0][0]; fast = 6.5 if form == "race" else 4 if form == "duel" else 1.9
    a = first if form not in ("rank", "test") or len(p["bids"]) < 7 else p["bids"][len(p["bids"]) // 3][0]; b = end - .7
    return ([[a, b, round(max(1, (b - a) / fast), 2)]] if b - a > .6 else []) + [[max(b, 0), end + (2.6 if last else .8 if form == "rank" else 1.2)]]


def at(t: float, parts: list, when: list) -> float | None:
    """Second t of the clip on the reel's clock. In a part that was cut out: the start of the next one. After the last: None."""
    for (a, b, *v), (x, y) in zip(parts, when):
        if t < b:
            return round(min(y, x + max(0, t - a) / (v[0] if v else 1)), 2)
    return None


def steps(row: list, parts: list, when: list, show=lambda b: money(b)) -> list[list]:
    """The bids as they are seen; those closer than five frames to the next one are left out."""
    s = [[x, show(b)] for t, b in row if (x := at(t, parts, when)) is not None]
    return [q for q, n in zip(s, [*s[1:], [1e9, ""]]) if n[0] - q[0] > .17]


def talk(cards: list, hammers: list, when: list, form: str, end: float) -> list[dict]:
    """A live commentary from second three to the last hammer, out of the measured bids. Since 1 Oct 2026 YouTube shows clips with nothing but a headline to nobody: it wants commentary and a story of our own."""
    say = []                                                                # (second, how much it matters, words)
    for k, ((c, p, parts, i), h) in enumerate(zip(cards, hammers)):
        w = when[i:i + len(parts)]; app, sold = p["app"], p["bids"][-1][1]; bids = [(x, b) for t, b in p["bids"] if (x := at(t, parts, w)) is not None and x < h - .3]
        if k:
            say.append((w[0][0] + .05, 3, f"number {len(cards) - k}: {p['card']}" if form == "rank" else f"card {k + 1}: {p['card']}" if form in ("test", "total") else f"now {c.get('name') or p['card']}. the app says {money(app)}"))
        for (_, a), (x, b) in zip(bids, bids[1:]):
            if level := next((n for n in (1000, 500, 100, 50, 10) if a < n <= b), 0):
                say.append((x, 2, f"{money(level)} is gone 💸"))
            elif a <= app < b:
                say.append((x, 2, "over the app price 📈"))
            elif b - a >= max(10, .12 * sold):
                say.append((x, 1, f"+{money(b - a)} in one bid 😳"))
        if t := next((t for t, left in p.get("clock", []) if left == 3 and t < p["sold"]), None):
            say.append((at(t, parts, w) or 0, 1, "3 seconds left ⏳"))
        if k < len(cards) - 1 and form != "rank":                         # in a ranking the box rings the till, the name of the next card tells more
            say.append((h, 4, f"SOLD {money(sold)} 🔨"))
    kept: list[tuple] = []
    for x in sorted(say, key=lambda x: (-x[1], x[0])):                       # what matters most first, each line at least a second
        if 3 <= x[0] <= end - 1 and all(abs(x[0] - y[0]) >= 1 for y in kept) and x[2] not in [y[2] for y in kept]:
            kept.append(x)
    kept.sort()
    return [top | {"at": round(a, 2), "until": round(min(b, end, a + 1.2 if "seconds left" in t else end), 2), "text": t} for (a, _, t), b in zip(kept, [*(x[0] for x in kept[1:]), end])]


def order(r: dict, prices: dict, campaign: str, tags: str) -> dict:
    shots, cards = [], []
    for j, c in enumerate(r["cards"]):
        c = {"src": c} if isinstance(c, str) else c; p = prices[c["src"]]; parts = c.get("cut") or cuts(p, r["form"], j == len(r["cards"]) - 1); i = len(shots)
        for k, (a, b, *v) in enumerate(parts):
            shots.append({"src": c["src"], "in": a, "out": b} | ({"speed": v[0]} if v and v[0] != 1 else {}) | ({"say": True} if "say" in v else {"say": True, "mute_words": True} if "hear" in v else {"sync": True}) | c.get("frame", frame(c["src"]))
                         | ({"fx": "whoosh"} if k == 0 and i else {}))
        cards.append((c, p, parts, i))
    when = lengths(shots); boxes, hammers, total = [], [], 0
    for k, (c, p, parts, i) in enumerate(cards):
        w = when[i:i + len(parts)]; name = c.get("name") or (p["card"] if r["form"] == "duel" else f"app {money(p['app'])}"); hammers.append(at(p["sold"], parts, w) or w[-1][1]); total += p["bids"][-1][1]
        boxes.append({"n": k + 1 if r["form"] == "test" else len(cards) - k, "name": name, "steps": steps(p["bids"], parts, w)} if r["form"] in ("rank", "test") else {"name": name, "steps": steps(p["bids"], parts, w)} if r["form"] == "duel" else [hammers[-1], money(total)])
    if r["form"] == "race":
        c, p, parts, _ = cards[0]; boxes = [{"name": "the app says", "steps": [[0, money(p["app"])]]}, {"name": "they bid", "steps": steps(p["bids"], parts, when)}]
        if r.get("clock"):                                                  # the clock in the film sits where YouTube and Instagram put their buttons
            boxes.append({"name": "time left", "steps": steps([x for x in p["clock"] if x[0] < p["sold"]], parts, when, lambda n: f"0:{n:02d}") + [[round(hammers[0], 2), "SOLD"]]})
    if r["form"] == "total":
        boxes = [{"name": r.get("box", "total"), "steps": [[0, "$0"], *boxes]}]
    last = cards[-1][1]; end = round(hammers[-1], 2); verdicts = [(round(h, 2), c["verdict"], p) for (c, p, *_), h in zip(cards, hammers) if c.get("verdict")]
    say = lambda t, p=last: t.format(card=p["card"], sold=money(p["bids"][-1][1]), app=money(p["app"]), gap=money(round(abs(p["bids"][-1][1] - p["app"]), 2)), bids=len(p["bids"]), total=money(total))
    voices = spoken(shots, {s["src"]: transcript(s["src"]) for s in shots if s.get("say") and not s.get("mute_words")})      # where the seller is heard his words take the headline's place
    live = [] if voices or verdicts or r.get("notes") or r.get("head_until") else talk(cards, hammers, when, r["form"], end)
    return LOOK | {"id": r["id"], "campaign": campaign, "title": f"{say(r['title'])} #Shorts", "caption": f"{say(r['caption'])} @whatprice_app\n\n{tags}", "why": r["why"], "headline": [say(h) for h in r["headline"]], "head_until": r.get("head_until") or min([round(v["at"], 2) for v in voices] + [v[0] for v in verdicts] + [n["at"] for n in live] + [end]),
                   "shots": shots} | {
        "notes": live + [top | {"fx": "pop"} | n | {"until": min(n.get("until", end), end), "text": say(n["text"])} for n in r.get("notes", [])] + [top | {"at": a, "until": min([b for b, *_ in verdicts if b > a] + [end]), "text": say(t, p), "fx": "ding"} for a, t, p in verdicts] + [top | {"at": end, "until": when[-1][1], "text": say(r["end"]), "fx": "impact"}],
        "board": {"y": 324 if r["form"] in ("rank", "test") else 316, "boxes": boxes}, "music": {"genre": "phonk", "gain": .8, "turn": round(max(0, (hammers[-2] if len(hammers) > 1 else boxes[-1]["steps"][-1][0])), 2), **r.get("music", {})}}


def main() -> int:
    c, only = sys.argv[1], sys.argv[2:]; home = ROOT / "campaigns" / c; prices, reels = (yaml.safe_load((home / f).read_text()) for f in ("prices.yaml", "price_reels.yaml")); rule = yaml.safe_load((home / "rules.yaml").read_text())["clip"]
    for r in reels:
        if not only or r["id"] in only:
            o = order(r, prices, c, " ".join(rule["required_hashtags"])); sec = lengths(o["shots"])[-1][1]
            if not rule["min_seconds"] <= sec <= rule["max_seconds"]:
                raise SystemExit(f"{r['id']}: {sec:.1f} seconds, allowed {rule['min_seconds']} to {rule['max_seconds']}")
            (home / "reels" / f"{r['id']}.yaml").write_text(yaml.safe_dump(o, sort_keys=False, allow_unicode=True, width=200)); print(f"{r['id']}: {sec:.1f} s, {' / '.join(o['headline'])}, {o['notes'][-1]['text']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
