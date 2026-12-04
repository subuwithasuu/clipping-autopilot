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
                r"archive\.org/(?:details|download)/([\w.-]+)", r"drive\.google\.com/file/d/([\w-]+)", r"vimeo\.com/(\d+)"):
        m = re.search(pat, u)
        if m:
            return m.group(1)
    return re.sub(r"\W+", "_", u)[-40:]


def download(url: str, out: Path, seconds: int = 1800, height: int = 720) -> str | None:
    """Download url to out (mp4, <= height p, first `seconds`). Returns None on success, else a short error."""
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
    yt = ROOT / ".venv" / "bin" / "yt-dlp"
    cmd = [str(yt) if yt.exists() else "yt-dlp", "-f", f"bv*[height<={height}]+ba/b[height<={height}]/b", "--merge-output-format", "mp4",
           "--download-sections", f"*0-{seconds}", "-o", str(out), url]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3000)
    return None if r.returncode == 0 and out.exists() else (r.stderr[-200:] or "yt-dlp failed")


if __name__ == "__main__":
    for u in ("https://www.twitch.tv/videos/123456", "https://rumble.com/v5abc12-title.html", "https://archive.org/details/foo_bar",
              "https://drive.google.com/file/d/1AbC-dEf/view", "https://youtu.be/dQw4w9WgXcQ", "https://x.com/a"):
        print(fetchable(u), video_id(u), u)
