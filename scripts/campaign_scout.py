"""Campaign scout: rank every Content Rewards campaign so we always work the best ones.

The Discover page is read once a day by the Claude task `clipping-campaign-scout` (owner's logged-in Chrome,
read-only, like a person would). It saves the page text; this script parses and scores it. No scraping here.

  python scripts/campaign_scout.py parse  discover.txt      -> state/campaigns/discover-<date>.json
  python scripts/campaign_scout.py score  [--details state/campaigns/details.json]
                                                            -> state/campaigns/ranking-<date>.md / .json

Score (higher is better), all parts visible in the output so the owner can see why:
  value   = rate per 1K (top of a range; "up to / by viewer country" x0.7) x sqrt(budget left, capped $25K)
  comp    = 1 / (1 + clippers per $100 left)                 crowded campaigns pay each clipper less
  life    = days of budget left at the current burn rate, /21, clamped 0.25-1
  fit     = (squared) niche fit for our page (business / mindset / podcasts / psychology / money / education = 1.0,
            general podcasts / talk = 0.6, entertainment 0.35, music / gaming / edits / GTA 0.15)
  platform= 0 if it pays only on TikTok (we can't post there from India), 0.6 if TikTok is most of it
  ours    = x1.3 if we already earn on it (state/clip_scores.csv), x1.1 if already joined
Skipped: under 15% or under $300 left, non-English, pool/contest formats we can't price, ended.
`details.json` (filled by the Claude task from each top campaign's page) adds platforms, niche, whether source
videos are provided and any rule that blocks us (e.g. "US accounts only", "must show face", "TikTok only").
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "state" / "campaigns"
FIT = [   # checked in this order; first match wins
    (0.15, r"music|sound campaign|song|freestyle|tour|performance|\bmv\b|edits|gta|roblox|call of duty|fortnite|"
           r"slots|gambl|meme|hardstyle|repost|logo campaign|minecraft|faze|tournament"),
    (1.0, r"business|entrepreneur|mindset|coach|mentor|money|finance|invest|psycholog|sales|marketing|founder|ceo|"
          r"startup|wealth|real estate|education|self.?improve|productiv|ai app|trading"),
    (0.6, r"podcast|interview|talk|show|speech|keynote|motivat"),
    (0.35, r"live|sport|pickleball|card break|fanatics|ebay|running|app|ugc|slideshow|energy drink|honey|documentary"),
]
NON_EN = r"\bFR\b|français|francais|arabic|عربي|non-english|español|deutsch|portugu|\(en |hindi"


def money(s: str) -> float | None:
    m = re.search(r"\$?\s*([\d.,]+)\s*([KkMm]?)", s or "")
    if not m:
        return None
    v = float(m.group(1).replace(",", ""))
    return v * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1)


def age_days(s: str) -> float:
    m = re.match(r"(\d+)\s*(h|d|w|mo|y)", s.strip())
    if not m:
        return 7
    return int(m.group(1)) * {"h": 1 / 24, "d": 1, "w": 7, "mo": 30, "y": 365}[m.group(2)]


def parse(text: str) -> list[dict]:
    """Parse the Discover 'All campaigns' page text (owner · age / title / $used / /$total / clippers / rate)."""
    lines = [re.sub("[\u2066\u2069]", "", ln).strip() for ln in text.splitlines()]   # drop bidi marks
    lines = [ln for ln in lines if ln]
    out, i = [], 0
    while i < len(lines) - 3:
        if lines[i + 1] == "·" and re.match(r"^\d+\s*(h|d|w|mo|y)$", lines[i + 2]):
            owner, age, title = lines[i], lines[i + 2], lines[i + 3]
            j = i + 4
            block = []
            while j < len(lines) and not (j + 1 < len(lines) and lines[j + 1] == "·") and lines[j] != "Load more campaigns":
                block.append(lines[j]); j += 1
            c = {"owner": owner, "age": age, "age_days": age_days(age), "title": title, "raw": block}
            if len(block) >= 2 and block[1].startswith("/"):
                c["used"], c["total"] = money(block[0]), money(block[1])
                c["clippers"] = int(re.sub(r"\D", "", block[2]) or 0) if len(block) > 2 else 0
                rate = block[-1]
                c["rate_text"] = rate
                nums = [float(x) for x in re.findall(r"\$([\d.]+)", rate)]
                c["rate"] = max(nums) if nums else None
                c["rate_varies"] = bool(re.search(r"up to|by viewer", " ".join(block), re.I)) or "–" in rate
                c["kind"] = "cpm"
            else:
                c["kind"] = "pool"
            out.append(c)
            i = j
        else:
            i += 1
    return out


def fit_of(c: dict) -> tuple[float, str]:
    t = f"{c['title']} {c['owner']}".lower()
    for score, pat in FIT:
        if re.search(pat, t):
            return score, re.search(pat, t).group(0)
    return 0.4, "unknown"


def joined_and_earning() -> tuple[set, set]:
    joined = {p.parent.name for p in (ROOT / "campaigns").glob("*/rules.yaml") if not p.parent.name.startswith("_")}
    earning = set()
    f = ROOT / "state" / "clip_scores.csv"
    if f.exists():
        earning = {r["campaign"] for r in csv.DictReader(open(f)) if int(r.get("views_total") or 0) > 1000}
    return joined, earning


def follower_count(platform: str) -> int:
    """Our own follower count, kept in state/accounts.json by the daily Claude task (0 if unknown)."""
    f = ROOT / "state" / "accounts.json"
    return int((json.loads(f.read_text()).get(platform) or {}).get("followers", 0)) if f.exists() else 0


def pages() -> list[dict]:
    import yaml
    f = ROOT / "config" / "pages.yaml"
    return yaml.safe_load(f.read_text())["pages"] if f.exists() else []


def page_fit(c: dict) -> tuple[str, str]:
    """Which of our pages a campaign belongs to (by keyword overlap with the page niches)."""
    t = f"{c['title']} {c['owner']}".lower()
    best, hits_best = ("", ""), 0
    for p in pages():
        hits = sum(1 for k in p["niches"].split() if len(k) > 2 and re.search(rf"\b{re.escape(k)}", t))
        if hits > hits_best:
            best, hits_best = (p["id"], p["status"]), hits
    return best


def topic_boost(c: dict) -> tuple[float, str]:
    """Campaigns about something rising right now (state/topics.json from research_brain.py) get up to +30%."""
    f = ROOT / "state" / "topics.json"
    if not f.exists():
        return 1.0, ""
    t = f"{c['title']} {c['owner']}".lower()
    for tp in json.loads(f.read_text()):
        if tp.get("momentum", 1) > 1 and any(len(k) > 2 and k.lower() in t for k in tp.get("keywords", [])):
            return min(1.3, 1 + 0.1 * tp["momentum"]), tp["name"]
    return 1.0, ""


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:48]


def score(cs: list[dict], details: dict) -> list[dict]:
    joined, earning = joined_and_earning()
    ranked = []
    for c in cs:
        d = details.get(slug(c["title"]), {})
        why = []
        c["slug"] = slug(c["title"])
        c["joined"] = any(j in c["slug"] or c["slug"].startswith(j) for j in joined)
        if c["kind"] != "cpm" or not c.get("rate") or not c.get("total"):
            c.update(score=0, skip="pool/contest or unreadable"); ranked.append(c); continue
        left = max(c["total"] - (c["used"] or 0), 0)
        c["left"], c["left_frac"] = left, left / c["total"]
        if re.search(NON_EN, f"{c['title']} {c['owner']}", re.I):
            c.update(score=0, skip="non-English"); ranked.append(c); continue
        if c["left_frac"] < 0.15 or left < 300:
            c.update(score=0, skip=f"only ${left:,.0f} left ({c['left_frac']:.0%})"); ranked.append(c); continue
        if d.get("blocked"):
            c.update(score=0, skip=f"blocked: {d['blocked']}"); ranked.append(c); continue
        rate = c["rate"] * (0.7 if c["rate_varies"] else 1)
        value = rate * math.sqrt(min(left, 25000))
        comp = 1 / (1 + c["clippers"] / max(left / 100, 1))
        burn = (c["used"] or 0) / max(c["age_days"], 1)
        days_left = left / burn if burn > 0 else 60
        life = min(1, max(0.25, days_left / 21))
        fit, fit_word = (d["fit"], "checked") if "fit" in d else fit_of(c)
        plats = [p.lower() for p in d.get("platforms", []) if p.lower() != "tiktok"]   # we can't use TikTok
        if d.get("platforms") and not plats:
            c.update(score=0, skip="pays only on TikTok"); ranked.append(c); continue
        pf = 1.0
        if d.get("pays_countries") and "instagram" in plats and follower_count("instagram") < 100:
            pf = (len(plats) - 0.8) / len(plats)   # Instagram earns ~nothing until 100 (US) followers
            why.append("IG unpaid <100 followers")
        platform = pf * (1.0 if not d.get("platforms") else min(1.0, 0.45 + 0.2 * len(plats)))
        ours = 1.3 if c["slug"] in earning else (1.1 if c["joined"] else 1.0)
        page, page_status = page_fit(c)
        if page and page_status != "live":
            fit = max(fit, 0.8)                      # it fits a page we don't have yet: report, don't work it
            why.append(f"needs {page}")
        boost, topic = topic_boost(c)
        if topic:
            why.append(f"rising topic: {topic}")
        s = value * comp * life * fit ** 2 * platform * ours * boost   # fit squared: off-niche clips hurt our page
        if page and page_status != "live":
            c["opportunity_only"] = True
        c.update(score=round(s, 2), parts={"value": round(value, 1), "comp": round(comp, 2), "life": round(life, 2),
                                           "days_left": round(days_left), "fit": fit, "fit_word": fit_word,
                                           "platform": platform, "ours": ours}, why=why)
        ranked.append(c)
    ranked.sort(key=lambda c: c["score"], reverse=True)
    return ranked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["parse", "score"])
    ap.add_argument("file", nargs="?")
    ap.add_argument("--details", default=str(OUT / "details.json"))
    ap.add_argument("--top", type=int, default=12)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    if a.cmd == "parse":
        cs = parse(Path(a.file).read_text(encoding="utf-8"))
        (OUT / f"discover-{today}.json").write_text(json.dumps(cs, indent=1))
        print(f"parsed {len(cs)} campaigns -> state/campaigns/discover-{today}.json")
        return 0
    src = Path(a.file) if a.file else max(OUT.glob("discover-*.json"))
    cs = json.loads(src.read_text())
    details = json.loads(Path(a.details).read_text()) if Path(a.details).exists() else {}
    ranked = score(cs, details)
    (OUT / f"ranking-{today}.json").write_text(json.dumps(ranked, indent=1))
    rows = ["| # | campaign | rate | left | clippers | days left | fit | score | joined | note |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    live = [c for c in ranked if c["score"] > 0 and not c.get("opportunity_only")]
    opp = [c for c in ranked if c["score"] > 0 and c.get("opportunity_only")]
    for k, c in enumerate(live[:a.top], 1):
        p = c["parts"]
        rows.append(f"| {k} | {c['title'][:48].replace('|', '/')} | {c['rate_text']} | ${c['left']:,.0f} | {c['clippers']} | "
                    f"{p['days_left']} | {p['fit']} ({p['fit_word']}) | {c['score']} | {'yes' if c['joined'] else ''} | "
                    f"{'; '.join(c['why'])}{'' if c['slug'] in details else ' needs page check'} |")
    if opp:
        rows += ["", "## Opportunities for pages we don't have yet", "",
                 "| campaign | rate | left | clippers | score | page |", "|---|---|---|---|---|---|"]
        rows += [f"| {c['title'][:48].replace('|', '/')} | {c['rate_text']} | ${c['left']:,.0f} | {c['clippers']} | "
                 f"{c['score']} | {'; '.join(c['why'])} |" for c in opp[:8]]
        tot = sum(c["left"] for c in opp)
        rows += ["", f"Total budget left in these: ${tot:,.0f}"]
    md = f"# Campaign ranking {today}\n\n" + "\n".join(rows) + "\n"
    (OUT / f"ranking-{today}.md").write_text(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
