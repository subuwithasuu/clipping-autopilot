#!/usr/bin/env python3
"""The owner says yes or no from the phone: GitHub mails an issue with the new reels, the answer to that mail decides. No Mac, no mail password.
  python scripts/owner_yes.py ask ID [ID ...]     one issue for these reels (on GitHub: it sends no mail about issues that you open yourself)
  python scripts/owner_yes.py answer              reads the comment that started the workflow (GITHUB_EVENT_PATH); only the owner's own words count
Answers: "yes" = all, "yes 1 3" = only these, "no 2 text too small" = the reason goes to the next orders."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
REPO, OWNER, LABEL = os.environ.get("GITHUB_REPOSITORY") or "subuwithasuu/clipping-autopilot", "subuwithasuu", "reel-yes"
QUEUE, ASKED = ROOT / "state" / "post_queue.json", ROOT / "state" / "reel_asks.json"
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


def channel_for(campaign: str, queue: list[dict]) -> str | None:
    """The channel of this campaign with the fewest reels waiting. One without a key yet only when there is no other: the reel goes out as soon as the owner signed in."""
    chans = {k: v for k, v in youtube().items() if campaign in v.get("campaigns", []) and not v.get("weak")}
    waiting = Counter(c for x in queue if x.get("youtube") == "ready" for c in x.get("channels", []))
    return min(chans, key=lambda c: (bool(chans[c].get("new")), waiting[c]), default=None)


def apply(queue: list[dict], ids: list[str], said: dict[int, tuple[bool, str]]) -> list[str]:
    lines, at = [], {x["id"]: x for x in queue}
    for i, (yes, why) in sorted(said.items()):
        x = at.get(ids[i - 1])
        if not x or x["status"] != "asked":
            lines.append(f"{i}: already decided"); continue
        if not yes:
            x |= {"status": "rejected", "why_not": why or "no reason given", "note": "the owner said no"}; lines.append(f"{i}: not posted" + (f" ({why}), the next reels will respect that" if why else "")); continue
        ch = (x.get("channels") or [channel_for(x["campaign"], queue)])[0]; x |= {"status": "approved", "note": "approved by the owner"} | ({"youtube": "ready", "channels": [ch]} if ch else {}) | {"instagram": x.get("instagram") or "ready"}      # goes out as soon as a page of the campaign has a key
        lines.append(f"{i}: approved, but {ch} has no key yet. It goes out as soon as you sign in to that channel once" if ch and youtube().get(ch, {}).get("new") else f"{i}: goes out on YouTube, {ch}, in the next free posting window" if ch else f"{i}: approved, but no YouTube channel with a key belongs to {x['campaign']}")
    return lines


def key_note(reels: list[dict], queue: list[dict]) -> list[str]:
    """A yes alone does not post on a channel without a key: say it in the question."""
    shut = sorted({c for x in reels if (c := (x.get("channels") or [channel_for(x["campaign"], queue)])[0]) and youtube().get(c, {}).get("new")})
    return [f"**{c}** has no key yet: they go out by themselves as soon as you sign in to that channel once. Your yes is kept until then." for c in shut] + [""] * bool(shut)


def ask(ids: list[str]) -> None:
    queue = {x["id"]: x for x in json.loads(QUEUE.read_text())}; asks = json.loads(ASKED.read_text()) if ASKED.exists() else {}
    files = [str(ROOT / "work" / "recipes" / f"{i}.mp4") for i in ids]
    if files := [f for f in files if Path(f).exists()]:                 # made elsewhere = already there
        gh("release", "upload", "clips", *files, "--clobber")
    url, pics, name = f"https://github.com/{REPO}/releases/download/clips", f"https://raw.githubusercontent.com/{REPO}/main/state/previews", ", ".join(sorted({queue[i]["campaign"] for i in ids}))
    body = [f"@{OWNER} {len(ids)} new reel{'s' * (len(ids) > 1)} for {name}. Answer this mail:", "", "- `yes` = post all", "- `yes 1` = only number 1", "- `no 2 the text is too small` = not this one, and why", "", *key_note([queue[i] for i in ids], list(queue.values()))]
    for k, i in enumerate(ids, 1):
        body += [f"### {k}. {queue[i]['title']}", f"[Watch the reel]({url}/{i}.mp4)", "", f"![pictures from the reel]({pics}/{i}.jpg)", ""]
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
    queue = json.loads(QUEUE.read_text()); lines = apply(queue, asks[n], said); QUEUE.write_text(json.dumps(queue, indent=1, ensure_ascii=False))
    left = [x["id"] for x in queue if x["id"] in asks[n] and x["status"] == "asked"]
    gh("issue", "comment", n, "--body", "\n".join(f"- {x}" for x in lines))
    if not left:
        gh("issue", "close", n)
    print("\n".join(lines))


if __name__ == "__main__":
    ask(sys.argv[2:]) if sys.argv[1:2] == ["ask"] else answer()
