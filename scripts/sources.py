"""Source-video helpers shared by produce.py / fetch_sources.py: which links we can download, a stable id, and a
download that works for non-YouTube hosts (Twitch VODs, Rumble, archive.org, Vimeo, campaign Google Drive / Dropbox files).
YouTube blocks GitHub IPs (needs the Mac + cookies); the others usually do not, so the cloud downloads them itself."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FETCHABLE = re.compile(r"youtu|\.mp4($|\?)|vimeo\.com/\d|twitch\.tv/videos/\d|rumble\.com/v|archive\.org/(details|download)/|drive\.google\.com/file/d/|dropbox\.com/s")


def fetchable(u: str) -> bool:
    return u.startswith("http") and bool(FETCHABLE.search(u))   # bare file names (Stylit_format.mp4) are not downloadable


def is_youtube(u: str) -> bool:
    return bool(re.search(r"youtu", u))


def video_id(u: str) -> str:
    for pat in (r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", r"twitch\.tv/videos/(\d+)", r"rumble\.com/(v[\w]+)",
                r"archive\.org/(?:details|download)/([\w.-]+)", r"drive\.google\.com/file/d/([\w-]+)", r"dropbox\.com/scl/fi/(\w+)", r"vimeo\.com/(\d+)"):
        m = re.search(pat, u)
        if m:
            return m.group(1)
    return re.sub(r"\W+", "_", u)[-40:]


PROXY_CAP_BYTES = int(2.3e9 * 0.9)      # IPRoyal plan: ~2.3 GB left, stop at 90% and open a needs-you issue (health.py reads state/proxy_budget.json)


def proxy_ok() -> bool:
    """Proxy fallback only if the owner approved it (config youtube_proxy_fallback), the secret is set and the GB budget is left."""
    import json, os, yaml
    if not os.environ.get("IPROYAL_PROXY"):
        return False
    if not yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()).get("youtube_proxy_fallback"):
        return False
    f = ROOT / "state" / "proxy_budget.json"
    return (json.loads(f.read_text()).get("bytes", 0) if f.exists() else 0) < PROXY_CAP_BYTES


def proxy_primary() -> bool:
    """Owner exception covers 'fallback after the bot check'. Going straight to the proxy (no direct try) needs config youtube_proxy_primary: true,
    which only the owner's approval of a widened exception may set."""
    import yaml
    return bool(yaml.safe_load((ROOT / "config" / "autopilot.yaml").read_text()).get("youtube_proxy_primary"))


def log_proxy_bytes(clip: str, n: int) -> None:
    import json
    f = ROOT / "state" / "proxy_budget.json"
    d = json.loads(f.read_text()) if f.exists() else {"bytes": 0, "clips": {}}
    d["bytes"] += n
    d["clips"][clip] = n
    d["gb_left"] = round(2.3 - d["bytes"] / 1e9, 3)
    d["capped"] = d["bytes"] >= PROXY_CAP_BYTES
    f.write_text(json.dumps(d, indent=1))


def download(url: str, out: Path, seconds: int = 1800, height: int = 720, section: tuple[int, int] | None = None,
             via_proxy: bool = False, audio: bool = False) -> str | None:
    """Download url to out (mp4, <= height p, first `seconds` or only `section`). Returns None on success, else a short error.
    YouTube bot check -> retry through the owner's proxy (IPROYAL_PROXY) only if proxy_ok(); via_proxy skips the direct try."""
    import os
    out.parent.mkdir(parents=True, exist_ok=True)
    if "drive.google.com/file/d/" in url:                 # public Drive file: direct download (no yt-dlp support)
        import requests
        fid = video_id(url)
        try:
            with requests.get(f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t", stream=True, timeout=60) as r:
                if r.status_code != 200 or "text/html" in r.headers.get("content-type", ""):
                    return f"drive: HTTP {r.status_code} or not public"
                with open(out, "wb") as f:
                    for ch in r.iter_content(1 << 20):
                        f.write(ch)
        except Exception as e:  # noqa: BLE001
            return f"drive: {e}"[:200]
        return None if out.exists() and out.stat().st_size > 100_000 else "drive: empty file"
    if "dropbox.com/scl/fi/" in url:                      # campaign-provided Dropbox file (public link): direct download, dl=1
        import requests
        try:
            with requests.get(re.sub(r"dl=0", "dl=1", url), stream=True, timeout=60) as r:
                if r.status_code != 200 or "text/html" in r.headers.get("content-type", ""):
                    return f"dropbox: HTTP {r.status_code} or not a file"
                with open(out, "wb") as f:
                    for ch in r.iter_content(1 << 20):
                        f.write(ch)
        except Exception as e:  # noqa: BLE001
            return f"dropbox: {e}"[:200]
        return None if out.exists() and out.stat().st_size > 100_000 else "dropbox: empty file"
    yt = ROOT / ".venv" / "bin" / "yt-dlp"
    fmt = "ba[ext=m4a]/ba" if audio else f"bv*[height<={height}]+ba/b[height<={height}]/b"
    sec = f"*{section[0]}-{section[1]}" if section else f"*0-{seconds}"
    cmd = [str(yt) if yt.exists() else "yt-dlp", "-f", fmt, *([] if audio else ["--merge-output-format", "mp4"]),
           "--download-sections", sec, "-o", str(out), url]
    def go(c):
        return subprocess.run(c, capture_output=True, text=True, timeout=3000)
    proxied = via_proxy and is_youtube(url) and proxy_ok()
    if via_proxy and not proxied:
        return "proxy not available (flag off, secret missing or budget used)"
    r = go([cmd[0], "--proxy", os.environ["IPROYAL_PROXY"], *cmd[1:]] if proxied else cmd)
    for _ in range(3 if proxied else 0):      # residential exit IPs rotate; some are flagged by YouTube: a fresh one usually passes
        if r.returncode == 0 or not re.search(r"(?i)not a bot|sign in to confirm", r.stderr):
            break
        r = go([cmd[0], "--proxy", os.environ["IPROYAL_PROXY"], *cmd[1:]])
    if r.returncode and not proxied and is_youtube(url) and re.search(r"(?i)not a bot|sign in to confirm", r.stderr) and proxy_ok():
        proxied = True
        r = go([cmd[0], "--proxy", os.environ["IPROYAL_PROXY"], *cmd[1:]])
    if proxied and out.exists():
        log_proxy_bytes(out.name, out.stat().st_size)      # file bytes only; protocol overhead is not counted (cap is 90% for that)
    return None if r.returncode == 0 and out.exists() else (next((l for l in r.stderr.splitlines() if "ERROR" in l), r.stderr[-200:])[:160] or "yt-dlp failed")


if __name__ == "__main__":
    for u in ("https://www.twitch.tv/videos/123456", "https://rumble.com/v5abc12-title.html", "https://archive.org/details/foo_bar",
              "https://drive.google.com/file/d/1AbC-dEf/view", "https://youtu.be/dQw4w9WgXcQ", "https://x.com/a"):
        print(fetchable(u), video_id(u), u)
