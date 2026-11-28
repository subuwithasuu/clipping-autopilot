"""Reply to comments on our own Instagram + Facebook posts (official Graph API). Part of the growth engine.

Replies raise engagement on the post (more distribution) and turn commenters into followers. Rules:
- only our own posts, only real comments (skip spam, links, promo, "dm me", our own replies)
- short, human, specific to the comment, no links, no hashtags, no begging for follows (one soft line at most
  every few replies), never argue; negative/hateful comments are skipped, not answered
- at most `max_per_run` replies per run; each comment answered once (state/engaged.json)
Needs the Page token to include instagram_manage_comments + pages_manage_engagement (owner_setup.zsh meta step).

  python scripts/engage.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
DONE = ROOT / "state" / "engaged.json"
V = os.environ.get("META_GRAPH_VERSION", "v25.0")
G = f"https://graph.facebook.com/{V}"
TOKEN, IG, PAGE = (os.environ.get(k, "") for k in ("META_PAGE_TOKEN", "META_IG_USER_ID", "META_PAGE_ID"))

REPLY_SCHEMA = {"type": "OBJECT", "properties": {"replies": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "id": {"type": "STRING"}, "action": {"type": "STRING", "enum": ["reply", "skip"]}, "text": {"type": "STRING"},
    "why": {"type": "STRING"}}, "required": ["id", "action", "text", "why"]}}}, "required": ["replies"]}


def call(method: str, path: str, **params) -> dict:
    params["access_token"] = TOKEN
    data = None
    url = f"{G}/{path}"
    if method == "GET":
        url += "?" + urllib.parse.urlencode(params)
    else:
        data = urllib.parse.urlencode(params).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read().decode(errors='replace')[:300]}") from None


def fresh_comments(done: set) -> list[dict]:
    out = []
    for m in call("GET", f"{IG}/media", fields="id,caption", limit=15).get("data", []):
        for c in call("GET", f"{m['id']}/comments", fields="id,text,username,timestamp", limit=50).get("data", []):
            if c["id"] not in done:
                out.append({"id": c["id"], "platform": "instagram", "post": (m.get("caption") or "")[:120],
                            "text": c.get("text", ""), "user": c.get("username", "")})
    if PAGE:
        for p in call("GET", f"{PAGE}/video_reels", fields="id,description", limit=15).get("data", []):
            for c in call("GET", f"{p['id']}/comments", fields="id,message,from", limit=50).get("data", []):
                if c["id"] not in done and (c.get("from") or {}).get("id") != PAGE:
                    out.append({"id": c["id"], "platform": "facebook", "post": (p.get("description") or "")[:120],
                                "text": c.get("message", ""), "user": (c.get("from") or {}).get("name", "")})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    cfg = yaml.safe_load((ROOT / "config" / "growth.yaml").read_text())["comment_replies"]
    if not cfg.get("enabled") or not TOKEN:
        print("comment replies off or no token"); return 0
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    try:
        new = fresh_comments(set(done))
    except RuntimeError as e:
        print(f"cannot read comments: {e}")           # health.py turns this into an owner step if it's a permission
        (ROOT / "state" / "engage_problem.txt").write_text(str(e))
        return 0
    new = [c for c in new if c["text"].strip() and not any(s in c["text"].lower() for s in cfg["skip_if_contains"])]
    if not new:
        print("no new comments"); return 0
    from google import genai
    from pick_moments import ask
    res = ask(genai.Client(api_key=os.environ["GEMINI_API_KEY"]), f"""You run the replies for "Scale Mindset Daily"
(business & mindset clips). Write a reply for each comment below, or skip it. Replies: 3-18 words, warm, specific to
what they said (answer questions briefly, add one useful thought, or ask a short follow-up question), no links, no
hashtags, no emojis spam (max 1), never argue or defend; skip hate, spam, bots, single emojis and anything you
can't answer honestly. Do not invent facts about the people in the clip. At most one in four replies may end
with a soft "more daily on the page" line.
COMMENTS: {json.dumps(new[:cfg['max_per_run'] * 2])}""", REPLY_SCHEMA)
    sent = 0
    for r in res["replies"]:
        c = next((x for x in new if x["id"] == r["id"]), None)
        if not c:
            continue
        if r["action"] == "reply" and sent < cfg["max_per_run"]:
            print(f"{c['platform']}: \"{c['text'][:60]}\" -> \"{r['text']}\"")
            if not a.dry_run:
                try:
                    call("POST", f"{c['id']}/replies" if c["platform"] == "instagram" else f"{c['id']}/comments",
                         message=r["text"])
                    sent += 1
                except RuntimeError as e:
                    print(f"  failed: {e}")
                    continue
        done[c["id"]] = r["action"]
    if not a.dry_run:
        DONE.write_text(json.dumps(done, indent=0))
    print(f"replied {sent}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
