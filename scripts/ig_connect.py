#!/usr/bin/env python3
"""Connects Instagram pages to the owner's own Meta app through "Unified login" (Meta closed the older way for this app; looked on 1 Jan 2027). No Facebook page, keys that do not end.
  python scripts/ig_connect.py secret     the owner pastes the app secret once (hidden). It is tried, kept in secrets/ until all pages are connected, then deleted
  python scripts/ig_connect.py done       deletes the app secret again: the pages' keys work without it"""
from __future__ import annotations

import getpass
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP, CONFIG, BACK, HOST = "1453297906954184", "1897782161537693", "https://subuwithasuu.github.io/ig", "https://graph.facebook.com/v27.0"      # none of these is secret
SECRET = ROOT / "secrets" / "meta_app_secret"


def call(path: str, **q) -> dict:
    try:
        with urllib.request.urlopen(f"{HOST}/{path}?{urllib.parse.urlencode(q)}", timeout=40) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:                                    # Meta says why; never the address, it holds the key
        raise SystemExit("Meta: " + str(json.loads(e.read() or b"{}").get("error", {}).get("message", e.code))[:200]) from None


def key_from(code: str) -> dict[str, dict]:
    """{page: its key entry} for everything the page's owner has shared with the app. Such a key does not end and works on graph.facebook.com, not on graph.instagram.com like the older ones."""
    got = call("oauth/access_token", client_id=APP, client_secret=SECRET.read_text().strip(), code=code, redirect_uri=BACK)["access_token"]
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return {x["username"]: {"token": got, "user_id": str(x["id"]), "made": now, "host": "https://graph.facebook.com", "ends": False} for x in call("me/assigned_instagram_accounts", fields="id,username", access_token=got)["data"]}


def keep(new: dict[str, dict]) -> None:
    f = ROOT / "secrets" / "ig_tokens.json"; old = json.loads(f.read_text()) if f.exists() else {}
    f.touch(mode=0o600); f.chmod(0o600); f.write_text(json.dumps(old | new, indent=1))


def main() -> int:
    if sys.argv[1:] == ["done"]:
        SECRET.unlink(missing_ok=True); print("the app secret is deleted here"); return 0
    s = getpass.getpass("Paste the app secret (it stays hidden), then Enter: ").strip()
    print(f"works: {call(APP, fields='name', access_token=f'{APP}|{s}')['name']}")
    SECRET.parent.mkdir(exist_ok=True); SECRET.touch(mode=0o600); SECRET.chmod(0o600); SECRET.write_text(s); return 0


if __name__ == "__main__":
    sys.exit(main())
