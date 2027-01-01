#!/usr/bin/env python3
"""The owner signs in to each YouTube channel once. The browser window that holds the channel opens by itself, one after the other; the owner only chooses the channel and presses Continue.
  .venv/bin/python scripts/youtube_sign_in.py            every channel of config/channels.yaml that has no key under its own name yet
  .venv/bin/python scripts/youtube_sign_in.py NAME ...   only these
Keys: secrets/yt_tokens/<channel>.json, never in git, never printed. Windows: config/pipeline.yaml, "youtube <handle>".
A key made while the Google app is in "Testing" ends after 7 days, so the first one is checked and the owner is sent to the Publish button first."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "addons"), str(ROOT)]
import youtube_api_upload as yt  # noqa: E402

KEYS, WAIT = ROOT / "secrets" / "yt_tokens", 3600
HAND_OVER = """In clipping-autopilot, folder secrets/yt_tokens, there are new channel keys: {names}. Copy these files into the same folder on my Oracle server, readable only for the owner (mode 600), as you did on 30 December. Do not print what is in them and do not put them on GitHub. Then run there: .venv/bin/python scripts/channels.py --keys, and tell me which channels have a key now."""


def missing(cfg: dict, keys: Path) -> list[str]:
    """Channels without a key under their own name. First the ones that cannot post at all, a weak channel last."""
    return sorted((n for n in cfg if not (keys / f"{n}.json").exists()), key=lambda n: (bool(cfg[n].get("weak")), not cfg[n].get("new")))


def whose(handle: str, cfg: dict) -> str | None:
    """The name in our list for a channel's @handle."""
    return next((n for n, c in cfg.items() if handle.lstrip("@").lower() == c.get("handle", n).lower()), None)


def say(text: str, title: str, button: str = "OK") -> subprocess.Popen:
    """A small notice that stays on the screen; it goes away with OK or when the channel is done."""
    return subprocess.Popen(["osascript", "-e", "on run a", "-e", 'display dialog (item 1 of a) with title (item 2 of a) buttons {item 3 of a} default button 1 giving up after 3600', "-e", "end run", text, title, button], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)


class Window(webbrowser.BaseBrowser):
    """Opens the page in the Chrome window that holds this channel."""

    def __init__(self, handle: str):
        super().__init__(); from stats import window
        self.folder, self.port = window("google" if handle == "app" else "youtube", handle)

    def open(self, url, new=0, autoraise=True):
        return subprocess.run(["open", "-na", "Google Chrome", "--args", f"--user-data-dir={self.folder}", "--no-first-run", "--no-default-browser-check", "--new-window", url]).returncode == 0


OWNER = re.compile(r"passkey|really you|(verify|confirm) (that )?it.?s you|enter your password|2-step|captcha|not a robot|enter the code|unusual activity|try another way|signed out", re.I)


def pick(names: list[str], handle: str) -> int:
    """Which row of Google's list is this channel. 0 = the account itself: its own channel has no row of its own."""
    plain = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())  # noqa: E731
    h = plain(handle); short = re.sub(r"(hq|d7h|w9c)$", "", h)
    return next((i for i, n in enumerate(map(plain, names)) if n and (h.startswith(n) or n.startswith(short))), 0)


class Walker(Window):
    """Goes through Google's pages by itself: channel, both boxes, Continue (the owner's order of 31 Dec 2026). Where Google asks whether it is really the owner it waits for the finger or password and presses nothing."""

    def __init__(self, handle: str):
        super().__init__(handle); self.handle = handle

    def open(self, url, new=0, autoraise=True):
        try:
            self.walk(url)
        except Exception as e:  # noqa: BLE001  let the sign-in end at once instead of after an hour
            print(f"   stopped: {type(e).__name__}", re.sub(r"\S+@\S+", "<mail>", str(e))[:140], flush=True); back = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["redirect_uri"][0]
            threading.Thread(target=lambda: urllib.request.urlopen(back + "?error=stopped", timeout=20), daemon=True).start()
        return True

    def walk(self, url):
        from playwright.sync_api import sync_playwright
        from stats import up
        if not up(self.port):
            subprocess.run(["open", "-g", "-na", "Google Chrome", "--args", f"--user-data-dir={self.folder}", f"--remote-debugging-port={self.port}", "--no-first-run", "--no-default-browser-check", "about:blank"], check=True)
            for _ in range(30):
                time.sleep(.5)
                if up(self.port):
                    break
            else:
                raise RuntimeError("this Chrome window is open without its port: close it once, then start me again")
        with sync_playwright() as p:
            g = p.chromium.connect_over_cdp(f"http://127.0.0.1:{self.port}").contexts[0].new_page(); g.goto(url, wait_until="domcontentloaded", timeout=45000)
            text = lambda: re.sub(r"\s+", " ", g.locator("body").inner_text()); sees = lambda q: q.count() and q.first.is_visible(); there = lambda: g.is_closed() or g.url.startswith("http://localhost")  # noqa: E731
            for _ in range(30):
                time.sleep(1.3)
                if there():
                    return
                t = text()
                if OWNER.search(t):
                    print("   waits for the owner's finger or password", flush=True); g.bring_to_front(); self.front(); start = time.time()
                    box = say(f"Google asks whether it is really you, for  @{self.handle}\n\nPress Continue on the page, then use your finger or password.\n\nEverything else goes by itself.", "Your finger, please")
                    while time.time() - start < WAIT and not there() and OWNER.search(text()):
                        time.sleep(1.5)
                    box.terminate(); continue
                unsafe, more, on = g.get_by_text(re.compile(r"^Go to .*unsafe", re.I)), g.get_by_text("Advanced", exact=True), g.get_by_role("button", name=re.compile(r"^(Continue|Allow)$"))
                if sees(unsafe) or sees(more):                     # "Google hasn't verified this app": it is the owner's own app
                    (unsafe if sees(unsafe) else more).first.click(); continue
                if "Choose your account" in t or "Choose an account" in t:
                    rows = [(r, x.split("\n")) for r in g.locator("[role=link], [data-identifier]").all() if r.is_visible() and (x := r.inner_text().strip()) and "Use another" not in x and x not in ("Help", "Privacy", "Terms")]
                    rows[pick([x[1] if len(x) > 1 and len(x[0]) == 1 else x[0] for _, x in rows], self.handle)][0].click(); time.sleep(1.5); continue
                for b in g.locator("input[type=checkbox]").all():
                    if not b.is_checked():
                        b.check(force=True); time.sleep(.4)
                if sees(on):
                    on.first.click(no_wait_after=True)
            raise RuntimeError("no way on from this page: " + text()[:80])

    def front(self):
        pid = subprocess.run(["pgrep", "-f", f"MacOS/Google Chrome --user-data-dir={self.folder} "], capture_output=True, text=True).stdout.split()
        if pid:
            subprocess.run(["osascript", "-l", "JavaScript", "-e", f'ObjC.import("AppKit"); $.NSRunningApplication.runningApplicationWithProcessIdentifier({pid[0]}).activateWithOptions(3)'], capture_output=True)


def sign_in(name: str, cfg: dict, nth: str) -> str:
    """-> 'ok', 'testing' (the app is not published yet) or the reason it did not work."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    handle = cfg[name].get("handle", name); webbrowser.register("clip-window", None, Walker(handle)); seat = (yaml.safe_load((ROOT / "config" / "pipeline.yaml").read_text())["windows"].get(f"youtube {handle}") or [0, 0])[2:]
    flow = InstalledAppFlow.from_client_secrets_file(str(yt.CLIENT), yt.SCOPES)
    try:
        c = flow.run_local_server(port=0, browser="clip-window", timeout_seconds=WAIT, authorization_prompt_message="", success_message=f"Done. You can close this window, the next channel opens by itself.",
                                  prompt="consent", **({"authuser": seat[0]} if seat else {}))
    except Exception as e:  # noqa: BLE001  the owner closed the page or a box was not ticked: say it, go on with the next channel
        return f"{type(e).__name__}: {str(e)[:120]}"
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
            project = json.loads(yt.CLIENT.read_text())["installed"]["project_id"]; Window("app").open(f"https://console.cloud.google.com/auth/audience?project={project}&authuser=0")      # only this account made the app, others see "access blocked"
            pressed = say("The Google app is still in Testing: a key would end in 7 days.\n\n1. On the page that just opened press  Publish app, then  Confirm.\n2. Then press the button here, the sign-in goes on.", "First publish the app", "It is published").communicate()[0]
            if tries[name] > 2 or b"It is published" not in pressed or b"gave up:true" in pressed:
                return 3
            todo.insert(0, name); continue
        if said.startswith("WSGITimeoutError"):
            print("nobody pressed anything for an hour: stopped, start me again when the owner is there"); break
        if said != "ok" and tries[name] < 2:
            todo.append(name)                                   # once more at the end
    if new := sorted(f.stem for f in KEYS.glob("*.json") if f.stat().st_mtime > start and f.stem in cfg):
        subprocess.run(["pbcopy"], input=HAND_OVER.format(names=", ".join(new)).encode()); subprocess.run(["open", "-a", "Antigravity"])
        say(f"{len(new)} channels are signed in.\n\nLast step: click into Antigravity's message box, press Cmd+V, send. It brings the keys to the server.", "Last step")
    left = missing(cfg, KEYS); print("still without a key:", ", ".join(left) or "none")
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
