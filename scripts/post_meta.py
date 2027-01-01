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


def reencode(video):
    """IG-safe copy: H.264 High yuv420p, 30 fps, AAC 128k, faststart, sized to <= ~15 MB (the rupload POST of 38-66 MB bodies fails with
    ProcessingFailedError 2026-12-04/05; 17-18 MB files were accepted). Video bitrate = what fits 15 MB, capped at 6 Mbps."""
    import subprocess
    out = video.rsplit(".", 1)[0] + "_ig.mp4"
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True).stdout.strip() or 30)
    vb = int(max(1_200_000, min(6_000_000, 15e6 * 8 / dur - 140_000)))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-b:v", str(vb), "-maxrate", str(int(vb * 1.3)), "-bufsize", str(vb * 2), "-r", "30", "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
                    "-movflags", "+faststart", out], check=True)
    return out


def too_heavy(video):
    import subprocess
    br = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=bit_rate", "-of", "csv=p=0", video],
                        capture_output=True, text=True).stdout.strip()
    return os.path.getsize(video) > 20_000_000 or (br.isdigit() and int(br) > 8_000_000)   # 38-66 MB uploads failed; 17-18 MB passed


def post_instagram(video, caption):
    if too_heavy(video):
        video = reencode(video)
        print("re-encoded for Instagram:", os.path.getsize(video), "bytes", flush=True)
    return _post_instagram(video, caption)


def _post_instagram(video, caption, link=""):
    """link = Meta fetches the film from there itself: the second way, for a page whose upload it refuses."""
    c = call("POST", f"{G}/{IG}/media", data=form({
        "media_type": "REELS", **({"video_url": link} if link else {"upload_type": "resumable"}), "caption": caption,
        "share_to_feed": "true", "access_token": TOKEN}))
    cid = c["id"]
    if not link:
        with open(video, "rb") as f:
            call("POST", c["uri"], data=f.read(), headers={
                "Authorization": f"OAuth {TOKEN}", "offset": "0", "file_size": str(os.path.getsize(video))})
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
        try:
            try:
                links["Instagram"] = post_instagram(a.video, caption)
            except SystemExit as e:                       # processing rejected: one retry with a clean re-encode
                if "_ig.mp4" in a.video or too_heavy(a.video):
                    raise
                print(f"Instagram rejected the file ({e}); retrying with a re-encode", flush=True)
                links["Instagram"] = _post_instagram(reencode(a.video), caption)
            print(f"Instagram: {links['Instagram']}  ({time.time() - t0:.0f}s)", flush=True)
        except (SystemExit, Exception) as e:  # noqa: BLE001 - non-retriable IG failure: say it once, keep Facebook going
            msg = f"INSTAGRAM_FAILED: {str(e)[:300]}"
            print(msg, flush=True)
            if a.only == "ig":
                sys.exit(msg)                             # the only job failed: the run fails (one email)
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
