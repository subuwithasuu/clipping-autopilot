#!/usr/bin/env python3
"""The owner signs in to each YouTube channel once. The browser window that holds the channel opens by itself, one after the other; the owner only chooses the channel and presses Continue.
  .venv/bin/python scripts/youtube_sign_in.py            every channel of config/channels.yaml that has no key under its own name yet
  .venv/bin/python scripts/youtube_sign_in.py NAME ...   only these
Keys: secrets/yt_tokens/<channel>.json, never in git, never printed. Windows: config/pipeline.yaml, "youtube <handle>".
A key made while the Google app is in "Testing" ends after 7 days, so the first one is checked and the owner is sent to the Publish button first."""
from __future__ import annotations

import json
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "addons"), str(ROOT)]
import youtube_api_upload as yt  # noqa: E402

KEYS, WAIT = ROOT / "secrets" / "yt_tokens", 3600


def missing(cfg: dict, keys: Path) -> list[str]:
    """Channels without a key under their own name. First the ones that cannot post at all, a weak channel last."""
    return sorted((n for n in cfg if not (keys / f"{n}.json").exists()), key=lambda n: (bool(cfg[n].get("weak")), not cfg[n].get("new")))


def whose(handle: str, cfg: dict) -> str | None:
    """The name in our list for a channel's @handle."""
    return next((n for n, c in cfg.items() if handle.lstrip("@").lower() == c.get("handle", n).lower()), None)


def say(text: str, title: str) -> subprocess.Popen:
    """A small notice that stays on the screen; it goes away with OK or when the channel is done."""
    return subprocess.Popen(["osascript", "-e", "on run a", "-e", 'display dialog (item 1 of a) with title (item 2 of a) buttons {"OK"} default button 1 giving up after 3600', "-e", "end run", text, title], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


class Window(webbrowser.BaseBrowser):
    """Opens the page in the Chrome window that holds this channel."""

    def __init__(self, handle: str):
        super().__init__(); from stats import window
        self.folder = window("youtube", handle)[0]

    def open(self, url, new=0, autoraise=True):
        return subprocess.run(["open", "-na", "Google Chrome", "--args", f"--user-data-dir={self.folder}", "--no-first-run", "--no-default-browser-check", "--new-window", url]).returncode == 0


def sign_in(name: str, cfg: dict, nth: str) -> str:
    """-> 'ok', 'testing' (the app is not published yet) or the reason it did not work."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    handle = cfg[name].get("handle", name); webbrowser.register("clip-window", None, Window(handle)); seat = (yaml.safe_load((ROOT / "config" / "pipeline.yaml").read_text())["windows"].get(f"youtube {handle}") or [0, 0])[2:]
    box = say(f"Google page for  @{handle}\n\n1. Choose the channel  @{handle}  (not the main account)\n2. \"Google hasn't verified this app\": Advanced, then Go to ...\n3. Tick both boxes, press Continue\n\nThe next channel opens by itself.", f"Channel {nth}")
    flow = InstalledAppFlow.from_client_secrets_file(str(yt.CLIENT), yt.SCOPES)
    try:
        c = flow.run_local_server(port=0, browser="clip-window", timeout_seconds=WAIT, authorization_prompt_message="", success_message=f"Done. You can close this window, the next channel opens by itself.",
                                  prompt="consent", **({"authuser": seat[0]} if seat else {}))
    except Exception as e:  # noqa: BLE001  the owner closed the page or a box was not ticked: say it, go on with the next channel
        return f"{type(e).__name__}: {str(e)[:120]}"
    finally:
        box.terminate()
    if not all(s in (c.granted_scopes or c.scopes or []) for s in yt.SCOPES):
        return "one of the two boxes was not ticked"
    got = yt.handle_of(c.token); mine = whose(got, cfg)
    if not mine:
        return f"{got or 'an account without a channel'} was chosen, that is none of our channels"
    if flow.oauth2session.token.get("refresh_token_expires_in"):
        return "testing"
    KEYS.mkdir(parents=True, exist_ok=True); f = KEYS / f"{mine}.json"; f.touch(mode=0o600); f.write_text(c.to_json()); f.chmod(0o600)
    return "ok" if mine == name else f"@{got.lstrip('@')} was chosen instead, its key is saved"


def main() -> int:
    cfg = yaml.safe_load((ROOT / "config" / "channels.yaml").read_text())["youtube"]; todo = sys.argv[1:] or missing(cfg, KEYS); tries: dict[str, int] = {}; start = time.time()
    while todo:
        name = todo.pop(0); key = KEYS / f"{name}.json"
        if key.exists() and (name not in sys.argv[1:] or key.stat().st_mtime > start):
            continue                                            # another window gave it already
        said = sign_in(name, cfg, f"{len(cfg) - len(missing(cfg, KEYS)) + 1} of {len(cfg)}"); tries[name] = tries.get(name, 0) + 1; print(f"{name}: {said}", flush=True)
        if said == "testing":
            project = json.loads(yt.CLIENT.read_text())["installed"]["project_id"]; subprocess.run(["open", f"https://console.cloud.google.com/auth/audience?project={project}"])
            say("The Google app is still in Testing: this key would end in 7 days.\n\nPress  Publish app  on the page that just opened, then  Confirm.", "First publish the app"); return 3
        if said.startswith("WSGITimeoutError"):
            print("nobody pressed anything for an hour: stopped, start me again when the owner is there"); break
        if said != "ok" and tries[name] < 2:
            todo.append(name)                                   # once more at the end
    left = missing(cfg, KEYS); print("still without a key:", ", ".join(left) or "none")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
