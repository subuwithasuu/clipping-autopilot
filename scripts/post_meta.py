"""Post one clip as a Reel to the Scale Mindset Daily Facebook Page and Instagram account (official Graph API).

Usage: post_meta.py VIDEO.mp4 CAPTION_FILE [--only ig|fb] [--dry-run]
Env (GitHub Secrets): META_PAGE_TOKEN (long-lived Page token), META_PAGE_ID, META_IG_USER_ID, META_GRAPH_VERSION.
Uses resumable uploads, so the video never needs a public URL. Prints the live links at the end and writes them to
$GITHUB_STEP_SUMMARY when present.
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

V = os.environ.get("META_GRAPH_VERSION", "v25.0")
G = f"https://graph.facebook.com/{V}"
TOKEN = os.environ.get("META_PAGE_TOKEN", "")
PAGE = os.environ.get("META_PAGE_ID", "")
IG = os.environ.get("META_IG_USER_ID", "")


def call(method, url, params=None, data=None, headers=None):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")
        sys.exit(f"Graph API error {e.code} on {method} {url.split('?')[0]}: {body[:600]}")


def form(d):
    return urllib.parse.urlencode(d).encode()


def post_instagram(video, caption):
    size = os.path.getsize(video)
    c = call("POST", f"{G}/{IG}/media", data=form({
        "media_type": "REELS", "upload_type": "resumable", "caption": caption,
        "share_to_feed": "true", "access_token": TOKEN}))
    cid, uri = c["id"], c["uri"]
    with open(video, "rb") as f:
        call("POST", uri, data=f.read(), headers={
            "Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(size)})
    for _ in range(90):                                   # up to ~7.5 min processing
        st = call("GET", f"{G}/{cid}", {"fields": "status_code,status", "access_token": TOKEN})
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"Instagram processing failed: {st}")
        time.sleep(5)
    else:
        sys.exit("Instagram processing timed out")
    pub = call("POST", f"{G}/{IG}/media_publish", data=form({"creation_id": cid, "access_token": TOKEN}))
    link = call("GET", f"{G}/{pub['id']}", {"fields": "permalink", "access_token": TOKEN}).get("permalink")
    return link


def post_facebook(video, caption):
    size = os.path.getsize(video)
    s = call("POST", f"{G}/{PAGE}/video_reels", data=form({"upload_phase": "start", "access_token": TOKEN}))
    vid, up = s["video_id"], s["upload_url"]
    with open(video, "rb") as f:
        call("POST", up, data=f.read(), headers={
            "Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(size)})
    call("POST", f"{G}/{PAGE}/video_reels", data=form({
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": caption, "access_token": TOKEN}))
    for _ in range(90):
        st = call("GET", f"{G}/{vid}", {"fields": "status", "access_token": TOKEN}).get("status", {})
        if st.get("video_status") == "ready" and (st.get("publishing_phase") or {}).get("status") == "complete":
            break
        if st.get("video_status") == "error":
            sys.exit(f"Facebook processing failed: {st}")
        time.sleep(5)
    return f"https://www.facebook.com/reel/{vid}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("caption_file")
    ap.add_argument("--only", choices=["ig", "fb"]); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    caption = open(a.caption_file, encoding="utf-8").read().strip()
    missing = [k for k, v in (("META_PAGE_TOKEN", TOKEN), ("META_PAGE_ID", PAGE), ("META_IG_USER_ID", IG)) if not v]
    if missing:
        sys.exit(f"Missing secrets: {', '.join(missing)}")
    if a.dry_run:
        me = call("GET", f"{G}/{PAGE}", {"fields": "name", "access_token": TOKEN})
        ig = call("GET", f"{G}/{IG}", {"fields": "username", "access_token": TOKEN})
        print(f"DRY RUN ok: Page '{me.get('name')}', Instagram @{ig.get('username')}, file {os.path.getsize(a.video)} bytes")
        return
    t0 = time.time()
    links = {}
    if a.only in (None, "ig"):
        links["Instagram"] = post_instagram(a.video, caption)
        print(f"Instagram: {links['Instagram']}  ({time.time() - t0:.0f}s)", flush=True)
    if a.only in (None, "fb"):
        links["Facebook"] = post_facebook(a.video, caption)
        print(f"Facebook: {links['Facebook']}  ({time.time() - t0:.0f}s)", flush=True)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a") as f:
            f.write("## Live links: paste into Content Rewards within 30 minutes\n\n")
            for k, v in links.items():
                f.write(f"- **{k}:** {v}\n")
            f.write(f"\nPosted in {time.time() - t0:.0f} s.\n")


if __name__ == "__main__":
    main()
