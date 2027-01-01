#!/usr/bin/env python3
"""New reels go out. Since 31 Dec 2026 without a question ("i cant approve everything so you post it"): what passed the strict look is posted by itself. ask_owner: true in config/autopilot.yaml brings the question back:
GitHub mails an issue with the new reels, the owner's answer to that mail decides. No Mac, no mail password.
  python scripts/owner_yes.py ask ID [ID ...]     these reels go out, or one issue for them when the owner wants to be asked (on GitHub: it sends no mail about issues that you open yourself)
  python scripts/owner_yes.py add ID [ID ...]     films made by hand (campaigns/*/reels/ID.yaml, work/recipes/ID.mp4): into the line in this order, then as "ask". Only after you have looked at them: AGENTS.md, "Making a clipping reel"
  python scripts/owner_yes.py unasked             reels a brand has approved and nobody has asked the owner about: one line per campaign, "campaign ID ID ..."
  python scripts/owner_yes.py answer              reads the comment that started the workflow (GITHUB_EVENT_PATH); only the owner's own words count
Answers: "yes" = all, "yes 1 3" = only these, "no 2 text too small" = the reason goes to the next orders."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REPO, OWNER, LABEL = os.environ.get("GITHUB_REPOSITORY") or "subuwithasuu/clipping-autopilot", "subuwithasuu", "reel-yes"
QUEUE, ASKED, MOST = ROOT / "state" / "post_queue.json", ROOT / "state" / "reel_asks.json", 6
YES, NO = "yes|y|ok|okay|approve|approved|post|go|haan|ha|good", "no|n|nope|reject|skip|nahi|change"
WORD = re.compile(rf"(?:^|(?<=[\s,;.]))(?P<w>{YES}|{NO})(?=$|[\s,;.:!])[\s,:]*(?P<n>(?:\d{{1,2}}(?:\s*(?:,|&|and)?\s*(?=\d)|(?=\D|$)))*)", re.I)


def gh(*a) -> str:
    r = subprocess.run(["gh", *a, "-R", REPO], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"gh {a[0]} {a[1]}: {r.stderr[:300]}")
    return r.stdout.strip()


def own_words(body: str) -> str:
    """The answer without the quoted mail below it."""
    out = []
    for line in body.replace("\r", "").split("\n"):
        if line.startswith(">") or re.match(r"^(On .+wrote:|-- ?|—|_{5,}|From: )", line.strip()):
            break
        out.append(line)
    return "\n".join(out).strip()


def verdicts(text: str, n: int) -> dict[int, tuple[bool, str]]:
    """{number: (yes?, reason)}. A yes or no counts only at the start of a line or after another decision, so that 'no, the text is not good' stays one no."""
    out: dict[int, tuple[bool, str]] = {}
    for line in filter(None, (x.strip() for x in re.split(r"\n|;|,\s*(?=(?:yes|no)\s+\d)", text, flags=re.I))):
        m = WORD.match(line)
        if not m:
            continue
        yes = bool(re.fullmatch(YES, m["w"], re.I)); which = [int(x) for x in re.findall(r"\d+", m["n"])] or [i for i in range(1, n + 1) if i not in out]
        for i in which:
            if 1 <= i <= n:
                out[i] = (yes, line[m.end():].strip(" ,.:;-")[:300])
    return out


def youtube() -> dict:
    return yaml.safe_load((ROOT / "config" / "channels.yaml").read_text())["youtube"]


def keyless() -> set[str]:
    """Channels that cannot post yet: the server's own list counts (state/channel_keys.json, scripts/channels.py), before there is one the word "new" in config/channels.yaml."""
    f, all_ = ROOT / "state" / "channel_keys.json", youtube()
    return set(all_) - (set(json.loads(f.read_text())) if f.exists() else {n for n, c in all_.items() if not c.get("new")})


def asks_first() -> bool:
    """Whether the owner wants to be asked before a reel goes out."""
    return bool((yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()) or {}).get("ask_owner", True))


def draft_first(root: Path, campaign: str) -> bool:
    """Whether this brand wants to see every reel before it is posted."""
    f = root / "campaigns" / campaign / "rules.yaml"
    return bool(f.exists() and ((yaml.safe_load(f.read_text()) or {}).get("workflow") or {}).get("drafts_need_preapproval"))


def channel_for(campaign: str, queue: list[dict]) -> str | None:
    """The channel of this campaign with the fewest reels waiting, for a free window or for the brand's yes. One without a key yet only when there is no other: the reel goes out as soon as the owner signed in."""
    chans = {k: v for k, v in youtube().items() if campaign in v.get("campaigns", []) and not v.get("weak") and not v.get("no_new")}
    waiting = Counter(c for x in queue if x.get("youtube") == "ready" or x.get("status") in ("ready", "draft_pending") for c in x.get("channels", []))
    shut = keyless(); return min(chans, key=lambda c: (c in shut, waiting[c]), default=None)


def apply(queue: list[dict], ids: list[str], said: dict[int, tuple[bool, str]], drafts: list[dict] | None = None, how: str = "approved by the owner") -> list[str]:
    """What the owner decided goes into the post queue. A reel whose brand wants drafts first and has not seen it for this channel goes to drafts instead (state/draft_queue.json): posted without that it earns nothing."""
    lines, at = [], {x["id"]: x for x in queue}
    for i, (yes, why) in sorted(said.items()):
        x = at.get(ids[i - 1])
        if not x or x["status"] != "asked":
            lines.append(f"{i}: already decided"); continue
        if not yes:
            x |= {"status": "rejected", "why_not": why or "no reason given", "note": "the owner said no"}; lines.append(f"{i}: not posted" + (f" ({why}), the next reels will respect that" if why else "")); continue
        seen = any((x.get("cleared") or {}).values()); ch = (x.get("channels") or [None if seen else channel_for(x["campaign"], queue + (drafts or []))])[0]
        if drafts is not None and ch and not seen and draft_first(ROOT, x["campaign"]):
            queue.remove(x); names = [youtube().get(ch, {}).get("handle", ch), *([ch] if x.get("instagram") in (None, "ready") else [])]      # the names on the brand's form: the channel, and the Instagram page of the same name unless the reel is there already
            drafts.append({**x, "status": "ready", "pages": list(dict.fromkeys(names)), "channels": [ch], "owner_yes": True, "uploaded": True, "created": datetime.now(timezone.utc).isoformat(timespec="minutes"), "note": f"{how}, waits for the brand"})
            lines.append(f"{i}: goes to the brand first, for {ch}. It is posted by itself as soon as the brand says yes"); continue
        x |= {"status": "approved", "note": how} | ({"youtube": "ready"} if ch else {}) | {"instagram": x.get("instagram") or "ready"}      # goes out as soon as a page of the campaign has a key
        lines.append(f"{i}: approved, but {ch} has no key yet. It goes out as soon as you sign in to that channel once" if ch in keyless() else f"{i}: goes out on YouTube{', ' + ch if x.get('channels') else ''}, in the next free posting window" if ch else f"{i}: approved, but no YouTube channel with a key belongs to {x['campaign']}")
    return lines


def key_note(reels: list[dict], queue: list[dict]) -> list[str]:
    """What a yes does not do by itself: say it in the question."""
    brand = {c for x in reels if draft_first(ROOT, c := x["campaign"])}; seen = all(any((x.get("cleared") or {}).values()) for x in reels)
    first = ["The brand has already said yes to these.", ""] if brand and seen else ["This brand wants to see every reel first: your yes sends them there, and they are posted by themselves as soon as the brand says yes.", ""] if brand else []
    shut = sorted({c for x in reels if (c := (x.get("channels") or [channel_for(x["campaign"], queue)])[0]) in keyless()})
    return first + [f"**{c}** has no key yet: they go out by themselves as soon as you sign in to that channel once. Your yes is kept until then." for c in shut] + [""] * bool(shut)


def head(x: dict) -> str:
    return re.sub(r"\W+", " ", x.get("hook") or x["id"]).strip().lower()


def add(root: Path, ids: list[str], queue: list[dict]) -> None:
    """Films made by hand get their place in the line. The order of the line is the order of posting."""
    from recipe_reel import lengths                                         # only here: the server has no Pillow
    for i in ids:
        order, film, used = next((root / "campaigns").glob(f"*/reels/{i}.yaml"), None), root / "work" / "recipes" / f"{i}.mp4", {head(x): x["id"] for x in queue}
        if any(x["id"] == i for x in queue):
            raise SystemExit(f"{i} is in the line already")
        if not order or not film.exists():
            raise SystemExit(f"{i}: no order or no film")
        if film.stat().st_mtime < order.stat().st_mtime:
            raise SystemExit(f"{i}: the film is older than its order, build it again")
        o, clip = yaml.safe_load(order.read_text()), (yaml.safe_load((order.parents[1] / "rules.yaml").read_text()) or {}).get("clip", {}); sec, lo, hi = lengths(o["shots"])[-1][1], clip.get("min_seconds", 5), clip.get("max_seconds", 60)
        if not lo <= sec <= hi:
            raise SystemExit(f"{i}: {sec:.1f} s, the brand wants {lo} to {hi}")
        x = {"id": i, "campaign": order.parts[-3], "file": f"work/recipes/{i}.mp4", "caption": o["caption"], "title": o["title"], "hook": " ".join(o["headline"]), "hook_style": "recipe",
             "source": o["shots"][0]["src"], "created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "status": "asked", "note": "made by hand"}
        if head(x) in used:
            raise SystemExit(f"{i}: {used[head(x)]} has the same headline, and no headline runs twice")
        queue.append(x)


def unasked(queue: list[dict], asks: dict) -> dict[str, list[str]]:
    """Reels that wait for the owner and are in no question yet, per campaign. One for each headline, because no headline runs twice; at most MOST waiting per campaign, the rest after the answer.
    shortcut: a reel the brand approved for Instagram only is left out, because no Instagram page has a key yet (31 Dec 2026)."""
    known, out = {i for ids in asks.values() for i in ids}, {}
    used, waits = {head(x) for x in queue if x["status"] != "asked" or x["id"] in known}, Counter(x["campaign"] for x in queue if x["status"] == "asked" and x["id"] in known)
    for x in queue:
        if x["status"] == "asked" and x["id"] not in known and head(x) not in used and waits[x["campaign"]] < MOST and (x.get("channels") or not x.get("cleared")):
            used.add(head(x)); waits[x["campaign"]] += 1; out.setdefault(x["campaign"], []).append(x["id"])
    return out


def ask(ids: list[str]) -> None:
    rows = json.loads(QUEUE.read_text()); queue = {x["id"]: x for x in rows}; asks = json.loads(ASKED.read_text()) if ASKED.exists() else {}
    if not (ids := [i for i in ids if not any(i in v for v in asks.values())]):
        print("all of them are in a question already"); return
    files = [str(ROOT / "work" / "recipes" / f"{i}.mp4") for i in ids]
    if files := [f for f in files if Path(f).exists()]:                 # made elsewhere = already there
        gh("release", "upload", "clips", *files, "--clobber")
    if not asks_first():
        f = QUEUE.with_name("draft_queue.json"); drafts = json.loads(f.read_text()) if f.exists() else []
        print("\n".join(apply(rows, ids, {i: (True, "") for i in range(1, len(ids) + 1)}, drafts, "passed the strict look, goes out without asking")))
        QUEUE.write_text(json.dumps(rows, indent=1, ensure_ascii=False)); f.write_text(json.dumps(drafts, indent=1, ensure_ascii=False)); return
    url, pics, name = f"https://github.com/{REPO}/releases/download/clips", f"https://raw.githubusercontent.com/{REPO}/main/state/previews", ", ".join(sorted({queue[i]["campaign"] for i in ids}))
    body = [f"@{OWNER} {len(ids)} new reel{'s' * (len(ids) > 1)} for {name}. Answer this mail:", "", "- `yes` = post all", "- `yes 1` = only number 1", "- `no 2 the text is too small` = not this one, and why", "", *key_note([queue[i] for i in ids], list(queue.values()))]
    for k, i in enumerate(ids, 1):
        body += [f"### {k}. {queue[i].get('title') or queue[i].get('hook') or i}", f"[Watch the reel]({url}/{i}.mp4)", "", *([f"![pictures from the reel]({pics}/{i}.jpg)", ""] if (ROOT / "state" / "previews" / f"{i}.jpg").exists() else [])]
    subprocess.run(["gh", "label", "create", LABEL, "-R", REPO, "--color", "FBCA04", "--description", "the owner says yes or no", "--force"], capture_output=True)
    n = gh("issue", "create", "--title", f"Yes or no? {len(ids)} new reel{'s' * (len(ids) > 1)} for {name}", "--body", "\n".join(body), "--label", LABEL, "--assignee", OWNER).rsplit("/", 1)[-1]
    asks[n] = ids; ASKED.write_text(json.dumps(asks, indent=1)); print(f"issue {n}: {len(ids)} reels")


def answer() -> None:
    e = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text()); n, asks = str(e["issue"]["number"]), json.loads(ASKED.read_text()) if ASKED.exists() else {}
    if e["comment"]["user"]["login"] != OWNER or n not in asks:
        print("not the owner, or not one of our questions"); return
    said = verdicts(own_words(e["comment"]["body"]), len(asks[n]))
    if not said:
        gh("issue", "comment", n, "--body", "I did not understand that. Please answer `yes`, `yes 1` or `no 2 because ...`"); return
    f = QUEUE.with_name("draft_queue.json"); queue, drafts = json.loads(QUEUE.read_text()), json.loads(f.read_text()) if f.exists() else []
    lines = apply(queue, asks[n], said, drafts); QUEUE.write_text(json.dumps(queue, indent=1, ensure_ascii=False)); f.write_text(json.dumps(drafts, indent=1, ensure_ascii=False))
    left = [x["id"] for x in queue if x["id"] in asks[n] and x["status"] == "asked"]
    gh("issue", "comment", n, "--body", "\n".join(f"- {x}" for x in lines))
    if not left:
        gh("issue", "close", n)
    print("\n".join(lines))


if __name__ == "__main__":
    if sys.argv[1:2] == ["unasked"]:
        print("\n".join(" ".join([c, *ids]) for c, ids in unasked(json.loads(QUEUE.read_text()), json.loads(ASKED.read_text()) if ASKED.exists() else {}).items()))
    elif sys.argv[1:2] == ["add"]:
        rows = json.loads(QUEUE.read_text()); add(ROOT, sys.argv[2:], rows); QUEUE.write_text(json.dumps(rows, indent=1, ensure_ascii=False)); ask(sys.argv[2:])
    else:
        ask(sys.argv[2:]) if sys.argv[1:2] == ["ask"] else answer()
