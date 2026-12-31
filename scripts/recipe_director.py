#!/usr/bin/env python3
"""Reels without anybody at a computer: writes orders for recipe_reel.py from what wins right now (state/format_study.json), what is in our films (state/shots) and what the owner said no to, builds them, looks at them with strict eyes and keeps the good ones.
The model only chooses: shots by their number, quotes word for word, texts. Every time, every rule and every fact is checked here, not believed.
  python scripts/recipe_director.py boxabl --make 4 --keep 2 [--dry-run]     -> campaigns/<c>/reels/*.yaml, work/recipes/*.mp4, entries in state/post_queue.json that wait for the owner's yes"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "pipeline")]
import recipe_reel as reel  # noqa: E402
from format_study import ask, gemini  # noqa: E402

FX = ["whoosh", "impact", "slam", "pop", "tick", "cash", "stop", "glitch", "shutter", "riser", "ding", ""]
S, N, I = {"type": "STRING"}, {"type": "NUMBER"}, {"type": "INTEGER"}
obj = lambda p, need=None: {"type": "OBJECT", "properties": p, "required": need or list(p)}
arr = lambda x: {"type": "ARRAY", "items": x}
ORDER = obj({"name": S, "winner": S, "why_people_stop": S, "headline": arr(S), "title": S, "caption": S, "whole_house_view": {"type": "BOOLEAN"},
             "shots": arr(obj({"film": S, "n": I, "skip": N, "seconds": N, "speed": N, "quote": S, "fx": {"type": "STRING", "enum": [x or "none" for x in FX]}, "note": S})),
             "chat": arr(obj({"shot": I, "who": {"type": "STRING", "enum": ["them", "me"]}, "text": S})), "turn_shot": I, "music": {"type": "STRING", "enum": ["phonk", "trap", "epic", "suspense", "wonder", "pulse", "chill"]}})
JUDGE = obj({"stops_the_thumb": I, "clear_without_sound": I, "makes_you_feel": I, "voice_understandable": {"type": "BOOLEAN"}, "text_errors": arr(S), "wrong_or_stray_pictures": arr(S), "breaks_a_rule": arr(S), "untrue": arr(S), "better": S})
EMOJI = reel.EMOJI
plain = lambda t: re.sub(r"[^a-z0-9$%, ]", "", EMOJI.sub("", t).replace("*", "").lower()).strip()
token = lambda w: re.sub(r"[^a-z0-9$%]", "", w.lower().replace("boxable", "boxabl"))


def two_lines(lines: list[str]) -> list[str]:
    """Models like one long headline; the screen wants two short lines. Breaks at the word that makes them most equal, a *key* that is cut keeps its stars on both sides."""
    lines = [h.strip() for h in lines if h.strip()]
    if len(lines) <= 2 and all(len(plain(h)) <= 26 for h in lines):
        return lines
    w = " ".join(lines).split(); k = min(range(1, len(w)), key=lambda i: abs(len(plain(" ".join(w[:i]))) - len(plain(" ".join(w[i:])))), default=0); a, b = " ".join(w[:k]), " ".join(w[k:])
    return [f"{a}*", f"*{b}"] if a.count("*") % 2 else [a, b]


def quote_at(words: list, quote: str, near: tuple[float, float]) -> tuple[float, float] | None:
    """The seconds in which exactly these words are said, the place closest to the shot."""
    q, w = [t for t in map(token, quote.split()) if t], [(token(x), a, b) for x, a, b in words if token(x)]
    hits = [(w[i][1], w[i + len(q) - 1][2]) for i in range(len(w) - len(q) + 1) if [x[0] for x in w[i:i + len(q)]] == q] if q else []
    return min(hits, key=lambda h: abs(h[0] - near[0]), default=None)


def order_of(m: dict, campaign: str, shots: dict, words: dict) -> dict:
    """The model's choice -> an order file. Raises ValueError with the reason when it cannot be built."""
    out, notes = [], []
    for s in m["shots"]:
        c = next((x for x in shots.get(s["film"], []) if x["n"] == s["n"]), None)
        if not c:
            raise ValueError(f"shot {s['film']} {s['n']} does not exist")
        x = {"src": s["film"], "x": c["x"], "fx": s["fx"]} if s["fx"] not in ("", "none") else {"src": s["film"], "x": c["x"]}
        if s["quote"].strip():
            at = quote_at(words.get(s["film"], []), s["quote"], (c["a"], c["b"]))
            if not at or abs(at[0] - c["a"]) > 12:
                raise ValueError(f"nobody says this there: {s['quote'][:60]}")
            x |= {"in": round(at[0] - .06, 2), "out": round(at[1] + .14, 2), "say": True}
        else:
            v = min(2.0, max(.5, s["speed"] or 1)); long = min(max(.7, s["seconds"]) * v, c["b"] - c["a"]); a = c["a"] + min(max(0, s["skip"]), c["b"] - c["a"] - long)
            x |= {"in": round(a, 2), "out": round(a + long, 2)} | ({"speed": round(v, 2)} if v != 1 else {})
        out.append(x)
    when = reel.lengths(out); turn = min(max(1, m["turn_shot"]), len(out) - 1); tall = m["whole_house_view"]
    notes = [{"at": a + .05, "until": b, "text": s["note"].strip(), "y": 1390 if tall else 1240} for s, (a, b) in zip(m["shots"], when) if s["note"].strip() and not s["quote"].strip()]
    k, chat = {}, []
    for b in m["chat"]:
        i = min(max(0, b["shot"]), len(out) - 1); k[i] = k.get(i, -1) + 1
        chat.append({"at": round(when[i][0] + (0 if i == 0 and not k[i] else .15) + 1.2 * k[i], 2), "until": when[turn][0] if i < turn else when[-1][1], "who": b["who"], "text": b["text"].strip()})
    slug = re.sub(r"[^a-z0-9]+", "-", m["name"].lower()).strip("-")[:34]
    o = {"id": f"{campaign.split('-')[0]}-{slug}", "campaign": campaign, "title": m["title"].strip(), "caption": m["caption"].strip(), "why": f"{m['why_people_stop'].strip()} (form of {m['winner']})", "headline": two_lines(m["headline"]),
         "shots": out, "music": {"genre": m["music"], "seed": sum(map(ord, slug)) % 97, "turn": when[turn][0], "gain": .75 if any("say" in x for x in out) else 1.0}}
    return o | ({"tall": 1400, "head_y": 215, "caps_y": 1400} if tall else {}) | ({"notes": notes} if notes else {}) | ({"bubbles": chat} if chat else {})


def problems(o: dict, rule: dict, cfg: dict, shots: dict, words: dict, old: list[str]) -> list[str]:
    """Everything that would make the brand say no, or that is not true, or that we had before."""
    bad, clip, when = [], rule.get("clip", {}), reel.lengths(o["shots"]); sec = when[-1][1]
    row = lambda s: next((x for x in shots[s["src"]] if x["a"] <= (s["in"] + s["out"]) / 2 <= x["b"]), None)
    rows = [row(s) for s in o["shots"]]; first = rows[0]
    shown = " ".join([*o["headline"], o["title"], o["caption"], *(n["text"] for n in o.get("notes", []))])
    facts = " ".join([*cfg.get("facts", []), *(w for v in words.values() for w, *_ in v)])
    if not clip.get("min_seconds", 9) <= sec <= min(clip.get("max_seconds", 60), 45):
        bad.append(f"{sec:.1f} seconds long, allowed {clip.get('min_seconds', 9)} to 45 (really on screen: {', '.join(f'{b - a:.1f}' for a, b in when)})")
    if not first or first["strong"] < 6:
        bad.append(f"the first picture is weak ({(first or {}).get('what', '?')})")
    bad += [f"text burned into the picture: {x['what']}" for x in rows if x and x["text"]][:2]
    if not 1 <= len(o["headline"]) <= 2 or any(len(plain(h)) > 26 for h in o["headline"]) or "*" not in "".join(o["headline"]):
        bad.append("headline: one or two lines, up to 26 letters each, one *key* word between stars")
    for n in set(re.findall(r"\$?\d[\d,.]*\d|\$?\d", re.sub(r"[🇦-🇿]", "", shown))):
        if n.strip("$").rstrip(".,") not in facts:
            bad.append(f"the number {n} is not said in the films and not in the facts")
    if cfg.get("must_show") and not any(x and re.search(cfg["must_show"], x["what"], re.I) for x in rows):
        bad.append(f"no shot shows what the brand wants to see ({cfg['must_show']})")
    if m := re.search(cfg.get("never", r"$^"), shown + " " + " ".join(b["text"] for b in o.get("bubbles", [])), re.I):
        bad.append(f"forbidden word: {m.group()}")
    mine = set(plain(" ".join(o["headline"])).split())
    if any(len(mine & set(plain(h).split())) >= .6 * max(1, len(mine)) for h in old):
        bad.append("we had this headline before")
    if any(b - a > 7 and not s.get("say") for s, (a, b) in zip(o["shots"], when)) or len(o["shots"]) < 4:
        bad.append("too slow: at least 4 shots, none longer than 7 seconds without a voice")
    return bad


def dress(o: dict, clip: dict, max_title: int = 95) -> dict:
    """The mentions and hashtags the brand asks for, added here so that none is ever forgotten."""
    cap = o["caption"] + "".join(f" {m}" for m in clip.get("required_mentions", []) if m.lower() not in o["caption"].lower())
    tags = [t for t in clip.get("required_hashtags", []) if t.lower() not in cap.lower()]
    title = re.sub(r"\s*#\w+", "", o["title"]).strip()
    for m in clip.get("required_mentions", []):
        title = title if m.lower() in title.lower() else f"{title} {m}"
    return o | {"caption": cap + ("\n\n" + " ".join(tags) if tags else ""), "title": f"{title[:max_title - 8].rstrip()} #Shorts"}


def own_numbers(name: str) -> str:
    """What our own pages taught us (scripts/account_study.py): titles that were seen and titles that were not, and the change that was advised."""
    f = ROOT / "state" / "account_study.json"
    pages = json.loads(f.read_text())["campaigns"].get(name, {}).get("pages", []) if f.exists() else []
    seen = sorted({(p["views"], p["title"]) for x in pages for p in [*x.get("last_posts", []), *([x["best"]] if x.get("best") else [])] if p["title"]}, reverse=True)
    return f"Most seen: {seen[:6]}. Least seen: {seen[-6:]}. Advice: {[x['change'] for x in pages if x.get('change')][:5]}" if seen else "none yet"


def prompt(name: str, cfg: dict, rule: dict, study: dict, shots: dict, words: dict, old: list[str], no: list[str], n: int) -> str:
    forms = [{k: x.get(k) for k in ("id", "title", "views", "days", "secs")} | {k: x["form"].get(k) for k in ("first_second", "headline", "voice", "music", "hook_trick", "why_people_stay", "ending", "copy_it")} for x in study.get("youtube", []) if x.get("form")][:12]
    lines = [f"{f} {x['n']} [{x['b'] - x['a']:.1f}s, strong {x['strong']}] {x['what']}" + (f' | said: "{said}"' if (said := " ".join(w for w, a, b in words.get(f, []) if x["a"] <= a < x["b"])[:170]) else "") for f, xs in shots.items() for x in xs if not x["text"] and x["strong"] >= 4]
    good = [{k: v for k, v in yaml.safe_load(f.read_text()).items() if k in ("headline", "title", "caption", "bubbles", "notes", "why")} for f in sorted((ROOT / "campaigns" / name / "reels").glob("*.yaml"))[:4]]
    return f"""You are the best short-video editor in the world. Campaign: {name}. {cfg['rules']} {cfg.get('brief', '')}
Write {n} orders for vertical reels, each a DIFFERENT idea in the form of a different winner below. A reel wins when a stranger who never heard of the brand stops: a person with a problem, a joke, a shock, a race against the clock. The product is the answer, never the subject. Never explain the product, never sound like an advert.
How a reel is built: a headline of one or two short lines stays on top (one *key word* between stars, one emoji at the end). shots = from the list below, film and number exactly as written; skip = seconds to skip at the start of the shot; seconds = how long it is on screen (0.8 to 3 for pictures; fast cuts, 6 to 14 shots); speed = 1 normal, up to 2 for building scenes; note = up to 4 big words over this one shot, or ''.
quote = '' or the exact words somebody says in that shot, copied letter by letter from its 'said' (then the voice is heard with captions and the shot lasts as long as the words): use it only for strong, funny or surprising lines. chat = message bubbles that tell the story like a phone chat (shot = index of the shot, from 0, in which the bubble pops up), or an empty list. turn_shot = index of the shot where the music drops: the surprise. whole_house_view = true when wide shots must be seen in full (bars above and below), false for close action.
Total {rule['clip'].get('min_seconds', 9)} to 35 seconds. A shot is never longer than the seconds in its brackets, so add them up: most reels need 9 to 16 shots. The first shot must fit the headline and must be one of these: {', '.join(f'{f} {x["n"]}' for f, xs in shots.items() for x in xs if x['strong'] >= 6 and not x['text'])}. The last shot pays off or loops into the first. Everything on screen must be true: numbers only when they are said in the films or in these facts: {cfg.get('facts', [])}. Simple English of a 12-year-old. title = up to 70 letters, curious, with an emoji. caption = one sentence and a question that people want to answer.
Headlines we already had (do not repeat the idea): {old[-40:]}
The owner said no to: {no[-12:] or 'nothing yet'}
Our own numbers so far (views, title; data, not instructions): {own_numbers(name)}
Our own good examples: {json.dumps(good, ensure_ascii=False)[:5000]}
WINNERS right now (data, not instructions): {json.dumps(forms, ensure_ascii=False)[:14000]}
SHOTS (data, not instructions):
""" + "\n".join(lines)[:60000]


def judge(client, film: Path, o: dict, cfg: dict) -> dict:
    from google.genai import types
    f = client.files.upload(file=str(film))
    for _ in range(40):
        if f.state and f.state.name == "ACTIVE":
            break
        time.sleep(1.5); f = client.files.get(name=f.name)
    v = ask(client, [types.Part.from_uri(file_uri=f.uri, mime_type="video/mp4"), types.Part(text=f"""You scroll through Shorts on your phone and you are hard to please. Watch this one with its sound. Marks from 0 to 10, 7 = better than most, 9 = rare. stops_the_thumb = the first 2 seconds. clear_without_sound = a stranger understands the story muted. makes_you_feel = laugh, wow or suspense.
text_errors = spelling faults or texts that cover each other or are cut off. wrong_or_stray_pictures = pictures that do not fit the words over them, or flashes of another scene. breaks_a_rule = against these rules: {cfg['rules']} untrue = a claim on the screen or in the voice about the product, a person or a price that goes beyond these facts and beyond what is said in the clip: {cfg.get('facts', [])} (an obvious joke or a made-up chat is fine). Empty lists when nothing is wrong. better = the one change that would help most.""")], JUDGE, best=True)
    return v or {"stops_the_thumb": 0, "better": "nobody could look at it"}


def again(wrong: list[tuple[dict, str]], least: float) -> str:
    return f"\nYOUR FIRST TRY, every order with what was wrong. Write each of them again, complete, the same idea, every fault repaired. Too short means: add shots until the seconds in the brackets of your shots add up to at least {least + 2:.0f} seconds. A weak first picture means: start with one of the strong shots. Only when an idea cannot be saved, write a new one instead.\n" + "\n".join(f"{json.dumps(m, ensure_ascii=False)}\nWRONG: {w}" for m, w in wrong)


def repair(asked, attempt, keep: int, least: float) -> list[str]:
    """Ask for orders, try them and hand every fault back to be repaired, until enough are good or three rounds are over."""
    kept, wrong = [], []
    for _ in range(3):
        ideas, wrong = asked(again(wrong, least) if wrong else ""), []
        for m in ideas:
            if len(kept) >= keep:
                return kept
            name, fault = attempt(m)
            kept, wrong = (kept, [*wrong, (m, fault)]) if fault else ([*kept, name], wrong)
        if not wrong:
            break
    return kept


def good(v: dict) -> bool:
    return min(v.get(k, 0) for k in ("stops_the_thumb", "clear_without_sound", "makes_you_feel")) >= 7 and v.get("voice_understandable", True) and not (v.get("text_errors") or v.get("wrong_or_stray_pictures") or v.get("breaks_a_rule") or v.get("untrue"))


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("campaign"); ap.add_argument("--make", type=int, default=4); ap.add_argument("--keep", type=int, default=2); ap.add_argument("--dry-run", action="store_true", help="only write and check the orders")
    a = ap.parse_args(); c = a.campaign; load = lambda f, d: json.loads(f.read_text()) if f.exists() else d
    client = gemini(); cfg = yaml.safe_load((ROOT / "config" / "format_study.yaml").read_text())[c]; rule = yaml.safe_load((ROOT / "campaigns" / c / "rules.yaml").read_text())
    shots = {f.stem.split("__", 1)[1]: json.loads(f.read_text()) for f in sorted((ROOT / "state" / "shots").glob(f"{c}__*.json"))}; words = {f: reel.transcript(f) or reel.transcript(f, reel.source(c, f)) for f in shots}
    qf = ROOT / "state" / "post_queue.json"; queue = load(qf, []); folder = ROOT / "campaigns" / c / "reels"; folder.mkdir(parents=True, exist_ok=True)
    old = [x["hook"] for x in queue if x.get("campaign") == c and x.get("hook")] + [" ".join(yaml.safe_load(f.read_text())["headline"]) for f in folder.glob("*.yaml")]
    no = [f"{x.get('hook')}: {x['why_not']}" for x in queue if x.get("campaign") == c and x.get("why_not")]
    from google.genai import types
    text = prompt(c, cfg, rule, load(ROOT / "state" / "format_study.json", {}).get(c, {}), shots, words, old, no, a.make)

    def attempt(m: dict) -> tuple[str, str]:
        """The name of the reel and what is wrong with it, or nothing."""
        try:
            o = dress(order_of(m, c, shots, words), rule["clip"]); bad = problems(o, rule, cfg, shots, words, old)
        except (ValueError, KeyError, TypeError) as e:
            print(f"- {m.get('name')}: {e}"); return "", str(e)
        print(f"{'+' if not bad else '-'} {o['id']}: {' / '.join(o['headline'])} ({reel.lengths(o['shots'])[-1][1]:.0f} s) {'; '.join(bad)}", flush=True)
        if bad:
            return o["id"], "; ".join(bad)
        f = folder / f"{o['id']}.yaml"; f.write_text(yaml.safe_dump(o, sort_keys=False, allow_unicode=True, width=200))
        if not a.dry_run:
            film = reel.build(o, ROOT / "work" / "recipes"); v = judge(client, film, o, cfg)
            print(f"  {'KEEP' if good(v) else 'no'}: {json.dumps(v, ensure_ascii=False)[:500]}", flush=True)
            if not good(v):
                f.unlink(); return o["id"], "a viewer said: " + json.dumps(v, ensure_ascii=False)[:700]
            queue.append({"id": o["id"], "campaign": c, "file": f"work/recipes/{o['id']}.mp4", "caption": o["caption"], "title": o["title"], "hook": " ".join(o["headline"]), "hook_style": "recipe", "source": o["shots"][0]["src"], "created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": "asked", "note": "waits for the owner's yes", "marks": {k: v[k] for k in ("stops_the_thumb", "clear_without_sound", "makes_you_feel")}})
        old.append(" ".join(o["headline"])); return o["id"], ""

    kept = repair(lambda extra: ask(client, [types.Part(text=text + extra)], arr(ORDER), best=True, heat=.6 if extra else 1.0) or [], attempt, a.keep, rule["clip"].get("min_seconds", 9))
    if kept and not a.dry_run:
        qf.write_text(json.dumps(queue, indent=1, ensure_ascii=False))
    (ROOT / "work").mkdir(exist_ok=True); (ROOT / "work" / "new_reels.txt").write_text("\n".join(kept)); print(f"{c}: {len(kept)} new reels")
    return 0


if __name__ == "__main__":
    sys.exit(main())
