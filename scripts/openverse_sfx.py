"""Free sound effects from the Openverse API (https://api.openverse.org, anonymous, official). CC0 / public-domain only (no attribution duty; CC-BY
would need credit in the caption, so it is not used). Every file used is logged with licence, creator and landing page to state/sound_sources.json.
Files are cached in state/sfx_cache/. pipeline/sound.py uses a cached 'whoosh' file when present and falls back to its synthesized whoosh otherwise.
  openverse_sfx.py search whoosh        list CC0 candidates (metadata only, nothing downloaded)
  openverse_sfx.py fetch whoosh         download the best short CC0 match into the cache and log it"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE, LOG = ROOT / "state" / "sfx_cache", ROOT / "state" / "sound_sources.json"
API = "https://api.openverse.org/v1/audio/"
UA = {"User-Agent": "clip-autopilot-sfx/1.0"}


def search(q: str, n: int = 10, max_ms: int = 4000) -> list[dict]:
    url = API + "?" + urllib.parse.urlencode({"q": q, "license": "cc0,pdm", "page_size": 20})
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        res = json.load(r)["results"]
    ok = [x for x in res if x.get("license") in ("cc0", "pdm") and x.get("url") and (x.get("duration") or 0) <= max_ms and (x.get("filesize") or 0) < 1_500_000]
    return ok[:n]


def fetch(q: str) -> Path | None:
    for x in search(q):
        ext = (x["url"].rsplit(".", 1)[-1] or "mp3")[:4]
        dst = CACHE / f"{q}_{x['id'][:8]}.{ext}"
        if not dst.exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            with urllib.request.urlopen(urllib.request.Request(x["url"], headers=UA), timeout=60) as r:
                dst.write_bytes(r.read(2_000_000))
        log = json.loads(LOG.read_text()) if LOG.exists() else []
        if not any(e["file"] == dst.name for e in log):
            log.append({"file": dst.name, "query": q, "license": x["license"], "license_url": x.get("license_url"), "creator": x.get("creator"),
                        "title": x.get("title"), "landing": x.get("foreign_landing_url"), "source": x.get("source"), "id": x["id"]})
            LOG.write_text(json.dumps(log, indent=1))
        return dst
    return None


def cached(q: str = "whoosh") -> Path | None:
    f = sorted(CACHE.glob(f"{q}_*")) if CACHE.exists() else []
    return f[0] if f else None


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "search":
        for x in search(a[1]):
            print(x["license"], x.get("duration"), x.get("filesize"), x.get("creator"), "|", x.get("title"), "|", x["url"])
    elif len(a) == 2 and a[0] == "fetch":
        print(fetch(a[1]) or "no CC0 match")
    else:
        sys.exit(__doc__)
