"""Mac: export the YouTube Studio login cookies (google.com + youtube.com only) from the helper Chrome profile to the Oracle ARM server
(~/yt_state.json, mode 600) so the ARM cron can upload clips (scripts/youtube_backfill.py). Needs the owner's approval in AGENTS.md first.
Never prints cookie values; the temp file is deleted."""
import json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
HOST = os.environ.get("ARM_HOST", "ubuntu@137.23.40.119")
KEY = str(Path.home() / ".ssh" / "oracle_free")
KEEP = ("google.", "youtube.")


def main() -> int:
    import youtube_upload
    from playwright.sync_api import sync_playwright
    os.environ.pop("YT_STATE", None)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "yt_state.json"
        os.umask(0o077)
        with sync_playwright() as p:
            ctx = youtube_upload.browser(p, headless=True)
            ctx.storage_state(path=str(f))
            ctx.close()
        st = json.loads(f.read_text())
        st["cookies"] = [c for c in st["cookies"] if any(k in c["domain"] for k in KEEP)]
        st["origins"] = [o for o in st["origins"] if any(k in o["origin"] for k in KEEP)]
        if not any(c["name"] in ("SID", "__Secure-1PSID") for c in st["cookies"]):
            print("no Google login cookies: run scripts/youtube_upload.py --login first"); return 1
        f.write_text(json.dumps(st))
        r = subprocess.run(["scp", "-q", "-i", KEY, str(f), f"{HOST}:~/yt_state.json.new"], capture_output=True, text=True)
        if r.returncode:
            print(f"scp failed: {r.stderr[-150:]}"); return 1
    subprocess.run(["ssh", "-i", KEY, HOST, "chmod 600 ~/yt_state.json.new && mv ~/yt_state.json.new ~/yt_state.json"], check=True)
    print(f"exported {len(st['cookies'])} cookies to ARM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
