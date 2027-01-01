#!/usr/bin/env python3
"""The owner's own step when a new posting key was made: copies the keys to the owner's server, readable only there, and asks the server which ones work. Prints names, never a key.
Needed because Antigravity, which did this before, can be out of quota. Same server and same way as scripts/export_cr_session.py.
  python scripts/keys_to_server.py [--dry-run]"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from export_cr_session import HOST, KEY  # noqa: E402

FAR = "clipping-autopilot/secrets"


def files() -> list[tuple[Path, str]]:
    """The Instagram keys, and the keys of YouTube channels that the server does not list yet (state/channel_keys.json)."""
    there = set(json.loads((ROOT / "state" / "channel_keys.json").read_text())); ig = ROOT / "secrets" / "ig_tokens.json"
    return ([(ig, f"{FAR}/ig_tokens.json")] if ig.exists() else []) + [(f, f"{FAR}/yt_tokens/{f.name}") for f in sorted((ROOT / "secrets" / "yt_tokens").glob("[!.]*.json")) if f.stem not in there and not f.stem[:4].isdigit()]


def main() -> int:
    for f, far in files():
        print(f"{f.name} -> server", flush=True)
        if "--dry-run" in sys.argv:
            continue
        for cmd in (["scp", "-q", "-i", KEY, str(f), f"{HOST}:{far}.new"], ["ssh", "-i", KEY, HOST, f"chmod 600 {far}.new && mv {far}.new {far}"]):       # first whole, then in place: a broken copy never replaces a good key
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
            if r.returncode:
                print(f"not copied: {r.stderr.strip()[-200:]}"); return 1
    if "--dry-run" in sys.argv:
        return 0
    r = subprocess.run(["ssh", "-i", KEY, HOST, "cd clipping-autopilot && ~/pw/bin/python scripts/ig_channels.py --keys; ~/pw/bin/python scripts/channels.py --keys"], capture_output=True, text=True, timeout=240)
    print(r.stdout.strip() or r.stderr.strip()[-300:]); return r.returncode


if __name__ == "__main__":
    sys.exit(main())
