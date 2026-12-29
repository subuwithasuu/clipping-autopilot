"""Mac: export ONLY the contentrewards.com login cookies from the helper Chrome profile and copy them to the Oracle ARM server
(owner-approved 2026-12-05, AGENTS.md). Run by mac_helper.py when the ARM reports a logged-out session (state/cr_status.json) or every 3 days.
Never prints cookie values; the temp file is deleted; remote file mode 600."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
HOST = os.environ.get("ARM_HOST", "ubuntu@137.23.40.119")
KEY = str(Path.home() / ".ssh" / "oracle_free")


def main() -> int:
    import cr_helper
    from playwright.sync_api import sync_playwright
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "cr_state.json"
        os.umask(0o077)
        lock = cr_helper.my_turn()
        with sync_playwright() as p:
            ctx = cr_helper.browser(p, headless=True)
            ctx.storage_state(path=str(f))
            ctx.close()
        lock.close()
        st = json.loads(f.read_text())
        st["cookies"] = [c for c in st["cookies"] if "contentrewards" in c["domain"]]
        st["origins"] = [o for o in st["origins"] if "contentrewards" in o["origin"]]
        if not st["cookies"]:
            print("no contentrewards cookies: log in on the Mac first (cr_helper.py --login)"); return 1
        f.write_text(json.dumps(st))
        r = subprocess.run(["scp", "-q", "-i", KEY, str(f), f"{HOST}:~/cr_state.json.new"], capture_output=True, text=True)
        if r.returncode:
            print(f"scp failed: {r.stderr[-150:]}"); return 1
    subprocess.run(["ssh", "-i", KEY, HOST, "chmod 600 ~/cr_state.json.new && mv ~/cr_state.json.new ~/cr_state.json"], check=True)
    print(f"exported {len(st['cookies'])} cookies to ARM")
    return 0


if __name__ == "__main__":
    sys.exit(main())
