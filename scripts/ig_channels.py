#!/usr/bin/env python3
"""Every Instagram page posts by itself through Meta's official Instagram API with Instagram login: no Facebook page, no browser, no Mac. Works like scripts/channels.py: one reel per page in each posting window, each reel on one page only.
  python scripts/ig_channels.py login       the owner pastes the key of one page (hidden); it is tried and kept in secrets/ig_tokens.json (never in git)
  python scripts/ig_channels.py             post what is due (the server runs this every 30 minutes) and renew old keys
  python scripts/ig_channels.py --dry-run | --keys
Where a key comes from: developers.facebook.com > our app > Instagram > API setup with Instagram login > Generate access tokens > Add account. It lives 60 days and renews itself here after 30.
Since 1 Jan 2027 our app gets its keys through scripts/ig_connect.py instead: they do not end and work on graph.facebook.com ("host" in the key file).
Pages and their campaigns: config/channels.yaml, part instagram. A reel takes part when state/post_queue.json says "instagram": "ready"."""
from __future__ import annotations

import copy
import getpass
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import channels as C  # noqa: E402
import merge_state  # noqa: E402
import post_meta as pm  # noqa: E402

KEYS, DONE, HOST = C.ROOT / "secrets" / "ig_tokens.json", C.STATE / "ig_posts.json", "https://graph.instagram.com"


def save(keys: dict) -> None:
    KEYS.parent.mkdir(exist_ok=True); KEYS.touch(mode=0o600); KEYS.chmod(0o600); KEYS.write_text(json.dumps(keys, indent=1))


def login() -> int:
    token = getpass.getpass("Paste the key of one page (it stays hidden), then Enter: ").strip()
    me = pm.call("GET", f"{HOST}/{pm.V}/me", {"fields": "user_id,username", "access_token": token})
    save(C.load(KEYS, {}) | {me["username"]: {"token": token, "user_id": str(me["user_id"]), "made": datetime.now(timezone.utc).isoformat(timespec="seconds")}})
    print(f"@{me['username']} works. Keys kept: {len(C.load(KEYS, {}))}"); return 0


def renew(keys: dict, now: datetime) -> list[str]:
    """Names whose key is dead."""
    dead = []
    for name, k in keys.items():
        if k.get("ends") is False or now - datetime.fromisoformat(k["made"]) < timedelta(days=30):
            continue
        try:
            k |= {"token": pm.call("GET", f"{HOST}/refresh_access_token", {"grant_type": "ig_refresh_token", "access_token": k["token"]})["access_token"], "made": now.isoformat(timespec="seconds")}; save(keys)
        except (Exception, SystemExit) as e:  # noqa: BLE001 - one page must not stop the others
            print(f"instagram: {name} key not renewed: {str(e)[:120]}"); dead.append(name)
    return dead


def post(name: str, k: dict, x: dict, now: datetime) -> dict:
    pm.G, pm.IG, pm.TOKEN = f"{k.get('host', HOST)}/{pm.V}", k["user_id"], k["token"]
    film = C.video(x)
    try:
        url = pm.post_instagram(film, x["caption"])
    except SystemExit as e:                                                 # refused while uploading, so nothing is online yet
        if "rupload" not in str(e):
            raise
        url = pm._post_instagram(film, x["caption"], f"https://github.com/{C.REPO}/releases/download/clips/{x['id']}.mp4")
    C.note("instagram", url, x, now)
    return {"channel": name, "clip": x["id"], "campaign": x["campaign"], "hook": x.get("hook", ""), "url": url, "at": now.isoformat(timespec="seconds")}


def main() -> int:
    if sys.argv[1:2] == ["login"]:
        return login()
    keys, dry = C.load(KEYS, {}), "--dry-run" in sys.argv; pages = yaml.safe_load((C.ROOT / "config" / "channels.yaml").read_text())
    if not keys:
        print("instagram: no page has a key yet"); return 0
    now = datetime.now(timezone.utc); dead = [] if dry else renew(keys, now)
    if "--keys" in sys.argv:
        print("\n".join(f"{'ok  ' if n in keys and n not in dead else 'none'} {n}" for n in pages["instagram"])); return 0
    if not dry and sorted(keys) != C.load(C.STATE / "ig_keys.json", []):
        (C.STATE / "ig_keys.json").write_text(json.dumps(sorted(keys), indent=1))       # names only, as in state/channel_keys.json
    sched, q, done = yaml.safe_load((C.ROOT / "config" / "posting.yaml").read_text())["schedule"], C.load(C.STATE / "post_queue.json", []), C.load(DONE, [])
    was, book = copy.deepcopy(q), C.STATE / "ig_fails.json"; fails = C.load(book, {}); before = copy.deepcopy(fails)
    for name, page in pages["instagram"].items():
        x = C.pick(name, page, sorted(q, key=lambda r: r.get("ig_fails", 0)), done, "instagram", "ig_pages") if name in keys and name not in dead and not C.signed_out("instagram", name) and C.due(name, sched, pages["per_day"], done, now) else None
        if not x:
            continue
        if dry:
            print("would post", x["id"], "on", name); done.append({"channel": name, "at": now.isoformat(), "hook": x.get("hook", "")}); continue
        try:
            p = post(name, keys[name], x, now)
        except (Exception, SystemExit) as e:  # noqa: BLE001
            said = f"{type(e).__name__}: {e}"[:220].replace(keys[name]["token"], "KEY"); x["ig_fails"] = x.get("ig_fails", 0) + 1                       # the reel stays ready, the next try takes another one: mostly it is the page that is refused, not the film
            fails[name] = {"n": fails.get(name, {}).get("n", 0) + 1, "why": said, "at": now.isoformat(timespec="minutes")}
            if '"code":190' in said:                                       # Meta: the key is no longer valid
                dead.append(name)
            print(f"instagram: {name} {x['id']} not posted: {said}")
        else:
            fails.pop(name, None); done.append(p); x["instagram"] = p["url"]; DONE.write_text(json.dumps(done, indent=1, ensure_ascii=False)); C.hand_in(x, "ig", "instagram", p["url"], now); print(f"instagram: {p['url']} on {name}")
        was = merge_state.keep(C.STATE / "post_queue.json", was, q)
        if x["instagram"].startswith("http") and not C.link_is_in(x["id"] + "_ig"):
            break
    if not dry and fails != before:
        book.write_text(json.dumps(fails, indent=1))
    if dead:
        print("instagram: new key needed: " + ", ".join(dead)); return 3
    if stuck := [f"{n}: {f['why']}" for n, f in fails.items() if f["n"] >= 3 and f != before.get(n)]:
        print("instagram: a page is refused again and again: " + "; ".join(stuck)); return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
