#!/usr/bin/env python3
"""Every YouTube channel posts by itself, from the server, through YouTube's official API. One reel per channel in each posting window (3 a day), each reel on one channel only.
  python scripts/channels.py             post what is due (the server runs this every 30 minutes)
  python scripts/channels.py --dry-run   say what would go where, post nothing
  python scripts/channels.py --keys      try every channel key, post nothing
  python scripts/channels.py --now NAME  post the next reel of one channel, whatever the hour
Switch: youtube_channels in config/autopilot.yaml. Channels, keys and their campaigns: config/channels.yaml. A reel takes part when state/post_queue.json says "youtube": "ready"."""
from __future__ import annotations

import argparse
import copy
import csv
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import youtube_api_upload as yt  # noqa: E402
import merge_state  # noqa: E402
from owner_yes import draft_first  # noqa: E402
from post_next import FIELDS, REPO, gh, load, yt_caption  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
START = time.monotonic()


def window_start(sched: dict, now: datetime) -> datetime | None:
    """The start of the posting window we are in, or None."""
    t = now.astimezone(ZoneInfo(sched["timezone"]))
    for w in sched["windows"]:
        a, b = ([int(x) for x in p.split(":")] for p in w.split("-"))
        if a <= [t.hour, t.minute] <= b:
            return t.replace(hour=a[0], minute=a[1], second=0, microsecond=0)
    return None


DAY = timedelta(hours=23)      # not 24: the rounds of the server come some seconds early or late, and every post would slip by half an hour a day until it misses its window


def due(name: str, sched: dict, per_day: int, done: list[dict], now: datetime) -> bool:
    """Once per window, each channel a little later than the one before: not all in the same minute."""
    start = window_start(sched, now)
    mine = [datetime.fromisoformat(p["at"]) for p in done if p["channel"] == name]
    return bool(start) and now >= start + timedelta(minutes=zlib.crc32(name.encode()) % 75) and not any(t >= start for t in mine) and sum(now - t < DAY for t in mine) < per_day


def unseen(name: str, done: list[dict]) -> bool:
    """YouTube shows this channel to nobody: its last two posts had under 20 views when they were five hours old or more (state/metrics.csv, read every three hours). A channel that is shown has hundreds by then."""
    tail, seen, f = lambda url: (url or "")[-11:], {}, STATE / "metrics.csv"
    if f.exists():
        with open(f, encoding="utf-8") as h:
            seen = {tail(r["url"]): float(r["views"] or 0) for r in csv.DictReader(h) if r["platform"] == "youtube" and float(r["hours_since_post"] or 0) >= 5}
    last = [seen[tail(p.get("url"))] for p in done if p["channel"] == name and tail(p.get("url")) in seen][-2:]
    return len(last) == 2 and max(last) < 20


def first_window(sched: dict, now: datetime) -> bool:
    return bool(start := window_start(sched, now)) and start.strftime("%H:%M") == sched["windows"][0].split("-")[0]


def same(hook: str) -> str:
    return re.sub(r"\W+", " ", hook or "").strip().lower()


def posted(platform: str) -> set[str]:
    """Every clip that is on this platform already, also those posted by hand (campaigns/*/posted.csv)."""
    out = set()
    for f in (ROOT / "campaigns").glob("*/posted.csv"):
        with open(f, encoding="utf-8") as h:
            out |= {r.get("clip_id") for r in csv.DictReader(h) if r.get("platform") == platform}
    return out


def line(queue: list[dict], fails: str) -> list[dict]:
    """Who is next: a reel the platform refused goes back, first: 1, 2, 3 goes before all the others."""
    return sorted(queue, key=lambda r: (r.get(fails, 0), r.get("first") or 99))


def pick(name: str, ch: dict, queue: list[dict], done: list[dict], field: str = "youtube", only: str = "channels") -> dict | None:
    """The next reel of this channel. A headline that already ran on any of our channels is not used again: viewers and YouTube both take twins for spam.
    Where the brand wants drafts first, only a channel its yes covers ("cleared", scripts/cr_helper.py): the site refuses every other link, and the views earn nothing."""
    used, ran = {same(p["hook"]) for p in done}, {p.get("clip") for p in done} | posted(field)
    may = lambda x: not draft_first(ROOT, x["campaign"]) or name in (x.get("cleared") or {}).get(field, [])
    return next((x for x in queue if x.get(field) == "ready" and may(x) and x["id"] not in ran and x["campaign"] in ch["campaigns"] and name in (x.get(only) or [name]) and same(x.get("hook")) not in used), None)


def signed_out(field: str, handle: str) -> bool:
    """Content Rewards takes no link of this page until the owner has signed in to it again there (state/cr_sign_in.json, scripts/cr_sign_in_again.py). A post without its link earns nothing, so there is none."""
    return handle.lower() in load(STATE / "cr_sign_in.json", {}).get(field, [])


def key_of(name: str, ch: dict) -> Path:
    """The key under the channel's own name (scripts/youtube_sign_in.py: it does not end) before the older one."""
    own = ROOT / "secrets" / "yt_tokens" / f"{name}.json"
    return own if own.exists() else ROOT / "secrets" / ch["key"]


def video(x: dict) -> str:
    """The file from this computer, or from the GitHub release where the reels wait for the server."""
    here, away = ROOT / x["file"], ROOT / "work" / "release" / f"{x['id']}.mp4"
    if here.exists():
        return str(here)
    if not away.exists():
        away.parent.mkdir(parents=True, exist_ok=True)
        gh("release", "download", "clips", "--pattern", f"{x['id']}.mp4", "-R", REPO, "--dir", str(away.parent), "--clobber")
    return str(away)


def public(vid: str) -> bool:
    """Whether a stranger can watch it."""
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v={vid}", timeout=30) as r:
            return r.status == 200
    except urllib.error.HTTPError:
        return False


def title_of(x: dict) -> str:
    return (x.get("title") or re.split(r"(?<=[.!?])\s", yt_caption(x).strip())[0])[:92]


def note(platform: str, url: str, x: dict, now: datetime) -> None:
    with open(ROOT / "campaigns" / x["campaign"] / "posted.csv", "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow({"platform": platform, "url": url, "posted_at": now.isoformat(timespec="seconds"), "clip_id": x["id"], "source_video": x.get("source", ""), "start_s": x.get("start", ""), "end_s": x.get("end", ""),
                                                       "length_s": "", "hook_style": x.get("hook_style", ""), "hook_text": x.get("hook", ""), "ab_group": "A", "music_track": "none", "music_licence": "none", "quality_gate": "pass"})


def hand_in(x: dict, short: str, platform: str, url: str, now: datetime) -> None:
    """The link goes to Content Rewards in the same run: it takes a link only within 30 minutes."""
    sq = load(STATE / "submit_queue.json", [])
    sq.append({"id": f"{x['id']}_{short}", "campaign": x["campaign"], "hook": x.get("hook", ""), "caption": x["caption"], "links": {platform: url}, "posted_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "status": "pending",
               **{k: x[k] for k in ("pages", "draft") if x.get(k)}})
    (STATE / "submit_queue.json").write_text(json.dumps(sq, indent=1))


def link_is_in(link: str) -> bool:
    """Hands the link of the post that just went out to Content Rewards, before the next channel posts (the owner: within 15 minutes, or there is no money). Three tries. False = post nothing more in this run: a reel without its link earns nothing."""
    for i in range(3):
        time.sleep(45 if i else 0)
        try:
            r = subprocess.run([sys.executable, "scripts/cr_helper.py", "submit", "--headless"], cwd=ROOT, capture_output=True, text=True, timeout=240); print((r.stdout + r.stderr).strip()[-300:], flush=True)
        except subprocess.TimeoutExpired:
            print("handing in took too long, once more", flush=True)
        if any(x["id"] == link and x["status"] == "done" for x in load(STATE / "submit_queue.json", [])):
            return time.monotonic() - START < 900                       # the other channels post in the next run, long before the runner's time limit
    print(f"the link {link} is not in: no more posts in this run", flush=True)
    return False


def post(name: str, ch: dict, x: dict, now: datetime) -> dict:
    said = yt.send(video(x), title_of(x), yt_caption(x), token_path=key_of(name, ch))
    url, stamp = f"https://www.youtube.com/shorts/{said['id']}", now.isoformat(timespec="seconds")
    p = {"channel": name, "shown_as": said.get("snippet", {}).get("channelTitle", ""), "clip": x["id"], "campaign": x["campaign"], "hook": x.get("hook", ""), "format": x.get("format", ""), "url": url, "at": stamp}
    note("youtube", url, x, now)
    return p


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--keys", action="store_true"); ap.add_argument("--now", default="")
    a = ap.parse_args()
    cfg, sched = yaml.safe_load((ROOT / "config" / "channels.yaml").read_text()), yaml.safe_load((ROOT / "config" / "posting.yaml").read_text())["schedule"]
    on, dead = (yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()) or {}).get("youtube_channels"), []
    if a.keys:
        for name, ch in cfg["youtube"].items():
            try:
                yt.creds(False, key_of(name, ch)); print("ok  ", name)
            except (Exception, SystemExit) as e:  # noqa: BLE001 - say it for every channel
                print("DEAD", name, type(e).__name__, str(e)[:90])
        return 0
    if not on and not a.dry_run:
        print("channels: switched off in config/autopilot.yaml"); return 0
    now, q, done = datetime.now(timezone.utc), load(STATE / "post_queue.json", []), load(STATE / "channel_posts.json", [])
    book = STATE / "yt_fails.json"; fails = load(book, {}); before = copy.deepcopy(fails)
    was = copy.deepcopy(q); have = sorted(n for n, ch in cfg["youtube"].items() if key_of(n, ch).exists())
    if os.environ.get("CR_STATE") and have != load(STATE / "channel_keys.json", []):
        (STATE / "channel_keys.json").write_text(json.dumps(have, indent=1))           # names only: everybody else sees which channels can post
    for name, ch in cfg["youtube"].items():
        if not (a.now == name or not a.now and due(name, sched, cfg["per_day"], done, now)):
            continue
        if signed_out("youtube", ch.get("handle", name)):
            continue
        if not a.now and unseen(name, done) and not first_window(sched, now):       # one try a day, no reel for nothing (the owner, 2 Jan 2027: "do what ever to get views")
            continue
        x = pick(name, ch, line(q, "yt_fails"), done)
        if not x and ch.get("also") and (a.now or due(name, sched, 1, done, now)):       # its own brand has said yes to nothing: one reel a day of another campaign, so that a channel people are shown does not stand idle
            x = pick(name, ch | {"campaigns": ch["also"]}, line(q, "yt_fails"), done)
        if not x or ch.get("new") and not key_of(name, ch).exists():      # new = waits for its first sign-in: no alarm
            continue
        if a.dry_run:
            print("would post", x["id"], "on", name); done.append({"channel": name, "at": now.isoformat(), "hook": x.get("hook", "")}); continue
        try:
            if why := yt.wrong_channel(key_of(name, ch), ch.get("handle", name), ch.get("video", "")):
                print(f"channels: nothing posted on {name}: {why}"); dead += [name] if "another channel" in why else []; continue
            p = post(name, ch, x, now)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - one channel must not stop the others
            said = f"{type(e).__name__}: {e}"[:200]
            if "invalid_grant" in said or "not logged in" in said:
                dead.append(name)
            else:
                x["yt_fails"] = x.get("yt_fails", 0) + 1                        # the reel stays ready, the next try takes another one: mostly it is the channel that is refused, not the film
                fails[name] = {"n": fails.get(name, {}).get("n", 0) + 1, "why": said, "at": now.isoformat(timespec="minutes")}
            print(f"channels: {name} {x['id']} not posted: {said}")
        else:
            fails.pop(name, None); p["public"] = public(p["url"].rsplit("/", 1)[1]); done.append(p); x["youtube"] = p["url"]
            hand_in(x, "yt", "youtube", p["url"], now); (STATE / "channel_posts.json").write_text(json.dumps(done, indent=1, ensure_ascii=False))
            print(f"channels: {p['url']} on {p['shown_as'] or name}, public: {p['public']}")
        was = merge_state.keep(STATE / "post_queue.json", was, q)
        if x["youtube"].startswith("http") and not link_is_in(x["id"] + "_yt"):
            break
    if not a.dry_run and fails != before:
        book.write_text(json.dumps(fails, indent=1))
    if dead:
        print("channels: sign in again: " + ", ".join(dead)); return 3
    if stuck := [f"{n}: {f['why']}" for n, f in fails.items() if f["n"] >= 3 and f != before.get(n)]:
        print("channels: a channel is refused again and again: " + "; ".join(stuck)); return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
