"""Mac: copy the YouTube Studio login (google.com + youtube.com cookies ONLY) from the owner's REAL Chrome profile to the Oracle ARM server
(~/yt_state.json, mode 600, Playwright storage_state format) for scripts/youtube_backfill.py. No automated browser, so Google does not block the login.
Needs the owner's approval in AGENTS.md first. Never prints cookie values; the temp file is deleted. macOS may ask once to let Python read "Chrome Safe Storage": click Allow.
  export_yt_session.py --list                    show Chrome profiles and their Google accounts
  export_yt_session.py --profile "Profile 2"     export that profile (default: the YT_PROFILE env or "Default")"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path

HOST = os.environ.get("ARM_HOST", "ubuntu@137.23.40.119")
KEY = str(Path.home() / ".ssh" / "oracle_free")
CHROME = Path.home() / "Library" / "Application Support" / "Google" / "Chrome"
KEEP = ("google.", "youtube.")
LOCAL = Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "yt_state.json"


def profiles():
    for d in sorted(CHROME.iterdir()):
        pf = d / "Preferences"
        if pf.exists() and (d.name == "Default" or d.name.startswith("Profile")):
            j = json.loads(pf.read_text())
            yield d.name, j.get("profile", {}).get("name", ""), [a.get("email") for a in j.get("account_info", [])]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true"); ap.add_argument("--local", action="store_true", help="write the cookie file for the Mac helper instead of the ARM"); ap.add_argument("--profile", default=os.environ.get("YT_PROFILE", "Default"))
    a = ap.parse_args()
    if a.list:
        for n, name, em in profiles():
            print(f"{n}: {name} {em}")
        return 0
    from yt_dlp.cookies import extract_cookies_from_browser
    jar = extract_cookies_from_browser("chrome", profile=a.profile)
    ck = [{"name": c.name, "value": c.value, "domain": c.domain, "path": c.path or "/", "expires": int(c.expires) if c.expires and 0 < c.expires < 2e10 else -1,
           "httpOnly": bool(c.has_nonstandard_attr("HttpOnly")), "secure": bool(c.secure), "sameSite": "Lax"}
          for c in jar if any(k in c.domain for k in KEEP)]
    if not any(c["name"] in ("SID", "__Secure-1PSID") for c in ck):
        print(f"profile {a.profile!r} has no Google login: log in to studio.youtube.com in that Chrome profile first"); return 1
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "yt_state.json"
        os.umask(0o077)
        f.write_text(json.dumps({"cookies": ck, "origins": []}))
        if a.local:
            dst = LOCAL; dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(f.read_text()); dst.chmod(0o600)
            print(f"exported {len(ck)} cookies from {a.profile} to {dst.name} (Mac)"); return 0
        r = subprocess.run(["scp", "-q", "-i", KEY, str(f), f"{HOST}:~/yt_state.json.new"], capture_output=True, text=True)
        if r.returncode:
            print(f"scp failed: {r.stderr[-150:]}"); return 1
    subprocess.run(["ssh", "-i", KEY, HOST, "chmod 600 ~/yt_state.json.new && mv ~/yt_state.json.new ~/yt_state.json"], check=True)
    print(f"exported {len(ck)} cookies from {a.profile} to ARM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
