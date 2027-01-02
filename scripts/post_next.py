"""Post the next due clip everywhere and print its live links (run by the Claude posting task, which then submits
the links in Content Rewards right away, so the 30-minute rule always holds).

Queues (written by produce.py / growth_reel.py / the draft-status check):
  state/post_queue.json    campaign clips ready to post (no approval needed, or the brand approved the draft)
  state/growth_queue.json  our own growth Reels (only if config/growth.yaml enabled: true)
Rules: config/posting.yaml (US evening windows, max posts/day/account, min gap), never the same clip twice.

Steps for one item: upload the file + caption to the GitHub release -> run the "Post clip now" workflow (IG + FB
via Graph API) -> read the 2 links -> YouTube Shorts upload via the helper Chrome (youtube_upload.py) -> append to
campaigns/<c>/posted.csv -> print JSON {"id", "campaign", "links": {...}, "youtube_failed": bool}.
If YouTube upload fails, the JSON says so and the Claude task uploads that one in the owner's Chrome instead.

  python scripts/post_next.py            # post one due item (or print {"nothing_due": true})
  python scripts/post_next.py --dry-run  # say what would be posted
  python scripts/post_next.py --force    # ignore the time window (manual run)
  python scripts/post_next.py --mac      # the loop on the Mac (core/publisher.py): only its own reels, status "mac_approved". Everybody else leaves those alone,
                                         # so the server, which runs this every 30 minutes, can never post the same reel a second time
Campaign clips go out only while `posting` is true in config/autopilot.yaml, wherever this runs. Growth Reels have their own switch.
"""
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
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

import merge_state

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
REPO = "subuwithasuu/clipping-autopilot"
FIELDS = ["platform", "url", "posted_at", "clip_id", "source_video", "start_s", "end_s", "length_s", "hook_style",
          "hook_text", "ab_group", "music_track", "music_licence", "quality_gate"]



def yt_caption(item):
    """YouTube needs its own brand handle (rules clip.youtube_mentions replaces clip.required_mentions, same order)."""
    f = ROOT / "campaigns" / item["campaign"] / "rules.yaml"
    clip = ((yaml.safe_load(f.read_text()) or {}).get("clip") or {}) if f.exists() else {}
    cap = item["caption"]
    for a, b in zip(clip.get("required_mentions") or [], clip.get("youtube_mentions") or []):
        cap = cap.replace(a, b)
    return cap

def load(p: Path, d):
    return json.loads(p.read_text()) if p.exists() else d


def in_window(cfg: dict, now: datetime) -> bool:
    tz = ZoneInfo(cfg["schedule"]["timezone"])
    t = now.astimezone(tz).strftime("%H:%M")
    return any(a <= t <= b for a, b in (w.split("-") for w in cfg["schedule"]["windows"]))


def by_hand() -> set[str]:
    """Campaigns whose page this script does not reach (pages in config/pipeline.yaml, and those you named by mail): you post them on other accounts, they take no room on this one."""
    pages = (yaml.safe_load((ROOT / "config" / "pipeline.yaml").read_text()) or {}).get("pages") or {}
    return {c for p in pages.values() if not p.get("api") for c in p.get("for") or []} | set(load(ROOT / "data" / "pages.json", {}))


def posts_today(now: datetime, campaign: str | None = None) -> tuple[int, datetime | None]:
    n, last, hand = 0, None, by_hand()
    others = {p.get("url") for p in load(STATE / "ig_posts.json", [])}      # the campaign's other pages (scripts/ig_channels.py) write into the same posted.csv, but take no room on this page
    files = [ROOT / "campaigns" / campaign / "posted.csv"] if campaign else list((ROOT / "campaigns").glob("*/posted.csv"))
    for f in files:
        if not f.exists() or (not campaign and f.parent.name in hand):
            continue
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["platform"] != "instagram" or not r.get("posted_at") or r.get("url") in others:
                continue
            t = datetime.fromisoformat(r["posted_at"].replace("Z", "+00:00"))
            if now - t < timedelta(hours=23):      # not 24, see DAY in channels.py
                n += 1
            last = max(last, t) if last else t
    return n, last


def gh(*a, check=True) -> str:
    return subprocess.run(["gh", *a], capture_output=True, text=True, check=check, cwd=ROOT).stdout


def last_on_page() -> datetime | None:
    """When the page last got a reel. The Mac and the server both post through this GitHub workflow, and neither sees the other's posted.csv in time."""
    runs = json.loads(gh("run", "list", "-R", REPO, "-w", "post-clip.yml", "-L", "10", "--json", "createdAt,conclusion", check=False) or "[]")
    return max((datetime.fromisoformat(r["createdAt"].replace("Z", "+00:00")) for r in runs if r["conclusion"] in ("success", "")), default=None)      # "": it is posting right now


def for_this_page(queue: list[dict]) -> list[dict]:
    """This program feeds one page, @scalemindsetdaily: only its campaigns (meta_page in config/channels.yaml), no headline twice, reels in the winners' form first."""
    f = ROOT / "config" / "channels.yaml"; theme = ((yaml.safe_load(f.read_text()) if f.exists() else {}).get("meta_page") or {}).get("campaigns"); same = lambda h: re.sub(r"\W+", " ", h or "").strip().lower()  # noqa: E731
    said = {same(r.get("hook_text")) for p in (ROOT / "campaigns").glob("*/posted.csv") for r in csv.DictReader(open(p, encoding="utf-8")) if r["platform"] == "instagram"} - {""}
    return sorted((x for x in queue if (not theme or x["campaign"] in theme) and same(x.get("hook")) not in said), key=lambda x: x.get("hook_style") != "recipe")


class SkipYT(Exception):
    pass


def allowed(campaign: str, platform: str) -> bool:
    """Campaign rules list the allowed platforms; one is skipped when the list exists and does not name it (Perplexity: no Facebook. CandyJar: no YouTube)."""
    f = ROOT / "campaigns" / campaign / "rules.yaml"
    try:
        pl = (yaml.safe_load(f.read_text()).get("platforms_allowed") or []) if f.exists() else []
    except Exception:  # noqa: BLE001
        pl = []
    return not pl or any(platform in str(x).lower() for x in pl)


def post_meta(item: dict) -> dict:
    rel = "clips" if item["kind"] == "campaign" else "growth"
    work = ROOT / "work" / "release"
    work.mkdir(parents=True, exist_ok=True)
    mp4, txt = work / f"{item['id']}.mp4", work / f"{item['id']}.txt"
    if not os.path.exists(os.path.join(ROOT, item["file"])):     # made by the cloud producer: file lives in the release
        gh("release", "download", rel, "--pattern", f"{item['id']}.mp4", "-R", REPO, "--dir", str(work), "--clobber")
        item["file"] = str(mp4)
    if os.path.abspath(os.path.join(ROOT, item["file"])) != str(mp4):
        subprocess.run(["cp", os.path.join(ROOT, item["file"]), str(mp4)], check=True)
    item["file"] = str(mp4)
    txt.write_text(item["caption"])
    if not gh("release", "view", rel, "-R", REPO, check=False):
        gh("release", "create", rel, "-R", REPO, "--title", rel, "--notes", "clip files", "--prerelease")
    gh("release", "upload", rel, str(mp4), str(txt), "-R", REPO, "--clobber")
    before = gh("run", "list", "-R", REPO, "-w", "post-clip.yml", "-L", "1", "--json", "databaseId", "-q", ".[0].databaseId",
                check=False).strip()
    gh("workflow", "run", "post-clip.yml", "-R", REPO, "-f", f"clip={item['id']}", "-f", f"release={rel}", *(["-f", f"only={item['only']}"] if item.get("only") else []))
    run_id = before
    for _ in range(30):
        time.sleep(4)
        run_id = gh("run", "list", "-R", REPO, "-w", "post-clip.yml", "-L", "1", "--json", "databaseId", "-q",
                    ".[0].databaseId", check=False).strip()
        if run_id and run_id != before:
            break
    subprocess.run(["gh", "run", "watch", run_id, "-R", REPO, "--exit-status"], capture_output=True, cwd=ROOT)
    links = {}
    for _ in range(8):                      # GitHub serves the log a bit after the run ends (links were lost 2026-12-03)
        logtxt = gh("run", "view", run_id, "-R", REPO, "--log", check=False)
        for plat, pat in (("instagram", r"Instagram: (https://\S+)"), ("facebook", r"Facebook: (https://\S+)")):
            m = re.search(pat, logtxt)
            if m:
                links[plat] = m.group(1)
        if len(links) == 2 or ("only" in item and links):
            break
        time.sleep(15)
    return links


def note(item: dict, **kw) -> None:
    """Writes into the reel's queue entry at once; None takes the field out."""
    f = STATE / ("post_queue.json" if item["kind"] == "campaign" else "growth_queue.json"); q = load(f, [])
    for x in q:
        if x["id"] == item["id"]:
            x |= kw
            for k in [k for k, v in kw.items() if v is None]:
                del x[k]
    f.write_text(json.dumps(q, indent=1, ensure_ascii=False))


def main() -> int:
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain; brain.close("publish")    # produce said a reel is ready to post: this stage has seen it
    except Exception:  # noqa: BLE001
        pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--force", action="store_true")
    ap.add_argument("--growth-only", action="store_true", help="Mac when Content Rewards runs on the ARM: only our own growth Reels (their files live on the Mac)")
    ap.add_argument("--mac", action="store_true", help="only the reels of the loop on this Mac")
    a = ap.parse_args()
    on = bool((yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()) or {}).get("posting"))
    cfg = yaml.safe_load((ROOT / "config" / "posting.yaml").read_text())
    growth = yaml.safe_load((ROOT / "config" / "growth.yaml").read_text())
    now = datetime.now(timezone.utc)
    def campaign_due(camp: str) -> bool:
        if a.force:
            return True
        pf = ROOT / "campaigns" / camp / "posted.csv"
        active_days = len({r["posted_at"][:10] for r in csv.DictReader(open(pf, encoding="utf-8")) if r.get("posted_at")}) if pf.exists() else 0
        is_new = camp in ("harley-cameron", "harley", "psyopanime") and active_days < 3
        cap = 2 if is_new else cfg["schedule"]["max_posts_per_day_per_account"]
        gap = 720 if is_new else cfg["schedule"]["min_gap_minutes"]
        cn, clast = posts_today(now, camp)
        if cn >= cap:
            return False
        if clast and now - clast < timedelta(minutes=gap):
            return False
        return True

    if not a.force and not in_window(cfg, now):
        print(json.dumps({"nothing_due": True, "why": "outside posting window"})); return 0
    raw = load(STATE / "post_queue.json", [])      # a clip posted with Facebook only (Instagram failed): retry Instagram alone, max 2 times
    was = copy.deepcopy(raw)
    for x in raw:                                   # the last run broke off between the post and the saving: nobody knows whether it is online, so it is never posted again by itself
        if x.pop("trying", None):
            x |= {"ig_tries": 9} if x.get("status") == "posted" else {"status": "post_failed", "note": "the last try broke off: look on the page whether it is online before it is posted again"}
    was = merge_state.keep(STATE / "post_queue.json", was, raw) if raw != was else was
    fix = next((x for x in raw if on and bool(x.get("mac")) == a.mac and x.get("status") == "posted" and {"instagram", "facebook"} & set(x.get("links") or {}) and ("instagram" not in x.get("links", {}) or ("facebook" not in x.get("links", {}) and allowed(x.get("campaign", ""), "facebook"))) and x.get("ig_tries", 0) < 3), None)
    if fix and not a.dry_run:
        fix |= {"ig_tries": fix.get("ig_tries", 0) + 1, "trying": now.isoformat(timespec="minutes")}; was = merge_state.keep(STATE / "post_queue.json", was, raw)
        miss = "instagram" if "instagram" not in fix.get("links", {}) else "facebook"     # retry the missing platform alone
        ig = post_meta({**fix, "kind": "campaign", "only": "ig" if miss == "instagram" else "fb"}).get(miss); fix.pop("trying")
        stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
        if ig:
            fix["links"][miss] = ig
            with open(ROOT / "campaigns" / fix["campaign"] / "posted.csv", "a", newline="", encoding="utf-8") as f:
                csv.DictWriter(f, fieldnames=FIELDS).writerow({"platform": miss, "url": ig, "posted_at": stamp, "clip_id": fix["id"], "source_video": fix.get("source", ""),
                    "start_s": fix.get("start", ""), "end_s": fix.get("end", ""), "length_s": "", "hook_style": fix.get("hook_style", ""), "hook_text": fix.get("hook", ""),
                    "ab_group": "A", "music_track": "none", "music_licence": "none", "quality_gate": "pass"})
            sq = load(STATE / "submit_queue.json", [])
            sq.append({"id": fix["id"] + "_ig", "campaign": fix["campaign"], "hook": fix.get("hook", ""), "caption": fix["caption"], "links": {miss: ig},
                       "posted_at": stamp, "status": "pending"})
            (STATE / "submit_queue.json").write_text(json.dumps(sq, indent=1))
        merge_state.keep(STATE / "post_queue.json", was, raw)
        print(json.dumps({"retry": fix["id"], "platform": miss, "link": ig})); return 0 if ig else 1
    posted_ids = set()                      # never post a clip twice, whoever posted it (task, helper, by hand)
    for f in (ROOT / "campaigns").glob("*/posted.csv"):
        posted_ids |= {r["clip_id"] for r in csv.DictReader(open(f, encoding="utf-8")) if r["platform"] != "youtube"}      # YouTube has its own program (channels.py)
    pq = [x for x in load(STATE / "post_queue.json", []) if x["id"] not in posted_ids]
    gq = [x for x in load(STATE / "growth_queue.json", []) if x["id"] not in posted_ids]
    item = None if a.growth_only or not on else next(({**x, "kind": "campaign"} for x in for_this_page(pq) if x["status"] in (("mac_approved",) if a.mac else ("ready", "approved")) and campaign_due(x["campaign"])), None)
    if not item and growth.get("enabled") and not a.mac and campaign_due("_growth"):
        g = next((x for x in gq if x["status"] == "ready" and ((ROOT / x["file"]).exists() or Path(x["file"]).exists() or x.get("uploaded"))), None)   # growth files live on the Mac: skip them elsewhere
        if g:
            item = {**g, "kind": "growth", "campaign": "_growth",
                    "caption": g.get("caption") or (Path(g["caption_file"]).read_text() if Path(g["caption_file"]).exists() else g["hook"])}
    if not item:
        print(json.dumps({"nothing_due": True, "why": "queues empty" if on else "posting is switched off in config/autopilot.yaml"})); return 0
    if a.dry_run:
        print(json.dumps({"would_post": item["id"], "campaign": item["campaign"]})); return 0
    if not a.force and (t := last_on_page()) and now - t < timedelta(minutes=cfg["schedule"]["min_gap_minutes"]):
        print(json.dumps({"nothing_due": True, "why": f"the page got a reel at {t:%H:%M} UTC"})); return 0
    if item["kind"] == "campaign" and not allowed(item["campaign"], "facebook"):
        item["only"] = "ig"                 # this campaign does not allow Facebook
    note(item, trying=now.isoformat(timespec="minutes"))      # written down before the post: a crash after it must never lead to a second one
    links = post_meta(item); note(item, trying=None)
    if not links:                           # the post workflow failed (e.g. Instagram rejected the file): NOT posted. Retry next tick, give up after 2.
        qf = STATE / ("post_queue.json" if item["kind"] == "campaign" else "growth_queue.json")
        q = load(qf, [])
        for x in q:
            if x["id"] == item["id"]:
                x["post_fails"] = x.get("post_fails", 0) + 1
                x["status"] = "post_failed" if x["post_fails"] >= 2 else x["status"]
        qf.write_text(json.dumps(q, indent=1))
        print(json.dumps({"id": item["id"], "post_failed": True, "note": "no links came back from the post workflow"}))
        return 1
    yt_failed = False
    acfg = yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text())
    yt_tokens_dir = ROOT / "secrets" / "yt_tokens"
    api = ((ROOT / "secrets" / "youtube_token.json").exists() or yt_tokens_dir.exists()) and acfg.get("youtube_api_upload")   # only after Google's audit
    manual = bool(acfg.get("youtube_manual_fallback"))      # owner uploads from the phone; OFF by default (owner wants zero manual work)
    try:
        if not api and not manual:
            raise SkipYT()
        ytc = yt_caption(item)
        title = re.split(r"(?<=[.!?])\s", ytc.strip())[0][:95]
        py_bin = str(ROOT / ".venv" / "bin" / "python") if (ROOT / ".venv" / "bin" / "python").exists() else sys.executable
        cmd = [py_bin,
               "scripts/youtube_api_upload.py" if api else "scripts/youtube_upload.py"]
        if api and yt_tokens_dir.exists():
            hints = [str(p).lower() for p in (item.get("pages") or [])] + [str(item.get("account") or "").lower()]
            tok = next((f for f in sorted(yt_tokens_dir.glob("*.json")) if any(h and h.split("-")[0] in f.stem.lower() for h in hints)), None)
            if tok:
                cmd += ["--token", str(tok)]
        cmd += [item["file"], title, ytc]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, cwd=ROOT)
        if r.returncode or "youtube.com/shorts/" not in r.stdout:
            raise RuntimeError((r.stderr or r.stdout)[-300:])
        links["youtube"] = r.stdout.strip().splitlines()[-1]
    except SkipYT:
        pass                                                # YouTube off until the API audit is approved (docs/youtube-audit-application.md)
    except Exception as e:  # noqa: BLE001
        yt_failed = True
        (STATE / "youtube_problem.txt").write_text(f"{now.isoformat()} {item['id']}: {e}")
        if manual:
            rel = "clips" if item["kind"] == "campaign" else "growth"
            thumb = ROOT / "work" / "release" / f"{item['id']}_thumb.jpg"      # thumbnail = the hook frame (frame 0)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", item["file"], "-frames:v", "1", "-q:v", "2", str(thumb)])
            if thumb.exists():
                gh("release", "upload", rel, str(thumb), "-R", REPO, "--clobber", check=False)
            yq = load(STATE / "youtube_manual.json", [])
            tags = " ".join(w for w in item["caption"].split() if w.startswith("#"))[:300]
            yq.append({"id": item["id"], "campaign": item["campaign"], "kind": item["kind"], "status": "waiting",
                       "download": f"https://github.com/{REPO}/releases/download/{rel}/{item['id']}.mp4",
                       "thumbnail": f"https://github.com/{REPO}/releases/download/{rel}/{item['id']}_thumb.jpg",
                       "title": (re.split(r"(?<=[.!?])\s", item["caption"].strip())[0][:90] + " #Shorts"),
                       "description": yt_caption(item), "tags": tags, "posted_at": now.isoformat(timespec="minutes")})
            (STATE / "youtube_manual.json").write_text(json.dumps(yq, indent=1))
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    camp_dir = ROOT / "campaigns" / (item["campaign"] if item["kind"] == "campaign" else "_growth")
    camp_dir.mkdir(exist_ok=True)
    pf = camp_dir / "posted.csv"
    new = not pf.exists()
    with open(pf, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for plat, url in links.items():
            w.writerow({"platform": plat, "url": url, "posted_at": stamp, "clip_id": item["id"],
                        "source_video": item.get("source", ""), "start_s": item.get("start", ""),
                        "end_s": item.get("end", ""), "length_s": "", "hook_style": item.get("hook_style", ""),
                        "hook_text": item.get("hook", ""), "ab_group": "A", "music_track": "none",
                        "music_licence": "none", "quality_gate": "pass"})
    if item["kind"] == "campaign" and links:          # cr_helper.py submits these right away (30-min rule)
        sq = load(STATE / "submit_queue.json", [])
        sq.append({"id": item["id"], "campaign": item["campaign"], "hook": item.get("hook", ""),
                   "caption": item["caption"], "links": links, "posted_at": stamp, "status": "pending"})
        (STATE / "submit_queue.json").write_text(json.dumps(sq, indent=1))
    qf = STATE / ("post_queue.json" if item["kind"] == "campaign" else "growth_queue.json")
    q = load(qf, [])
    for x in q:
        if x["id"] == item["id"]:
            x["status"], x["posted_at"], x["links"] = "posted", stamp, links
    qf.write_text(json.dumps(q, indent=1))
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain
        brain.log("publish", f"posted {item['id']} ({','.join(links)})", "early_signals: measure retention at 6-48 h", to="early_signals")
    except Exception:  # noqa: BLE001 - the conductor must never break a stage
        pass
    print(json.dumps({"id": item["id"], "campaign": item["campaign"], "kind": item["kind"], "links": links,
                      "youtube": "failed" if yt_failed else ("uploaded" if "youtube" in links else "skipped: not enabled"), "youtube_failed": yt_failed, "file": item["file"], "caption": item["caption"],
                      "submit_by": (now + timedelta(minutes=30)).isoformat(timespec="minutes")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
