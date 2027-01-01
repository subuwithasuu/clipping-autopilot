#!/usr/bin/env python3
"""Instagram pages: one reel per page and window, only pages with a key, no twins, old keys renewed, dead keys reported, a key never printed."""
import contextlib
import io
import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import ig_channels as I  # noqa: E402

now = datetime.now(timezone.utc)
with tempfile.TemporaryDirectory() as t:
    (Path(t) / "config").mkdir(); I.C.ROOT = Path(t); (Path(t) / "config/posting.yaml").write_text((R / "config/posting.yaml").read_text())      # its own pages: which page belongs to which campaign changes
    (Path(t) / "config/channels.yaml").write_text("per_day: 3\ninstagram: {founderpitchdaily: {campaigns: [boxabl]}, startupstagedaily: {campaigns: [boxabl]}, foldablehomeclipshq: {campaigns: [boxabl]}}")
    I.C.STATE, I.KEYS, I.DONE, calls, sent, noted = Path(t), Path(t) / "k.json", Path(t) / "ig.json", [], [], []
    I.C.due = lambda name, sched, per_day, done, at: not any(p["channel"] == name for p in done)
    I.C.video, I.C.note = lambda x: "film.mp4", lambda *a: noted.append(a[0])
    reel = lambda i, hook, **k: {"id": i, "campaign": "boxabl", "hook": hook, "caption": "c", "instagram": "ready"} | k
    q = [reel("a", "One"), reel("b", "one!"), reel("c", "Two", campaign="parrot-finance"), reel("d", "Three", instagram="no"), reel("e", "Four")]
    (I.C.STATE / "post_queue.json").write_text(json.dumps(q))
    key = lambda n, days: {"token": f"SECRET-{n}", "user_id": n, "made": (now - timedelta(days=days)).isoformat()}
    I.save({"founderpitchdaily": key("1", 40), "startupstagedaily": key("2", 1), "foldablehomeclipshq": key("3", 40)})
    assert oct(I.KEYS.stat().st_mode)[-3:] == "600"

    def call(method, url, params=None, **k):
        calls.append(url)
        if params["access_token"] == "SECRET-3":
            sys.exit("Graph API error 400: key SECRET is dead")
        return {"access_token": "SECRET-new"}
    I.pm.call, I.pm.post_instagram = call, lambda video, cap: sent.append((I.pm.IG, I.pm.TOKEN)) or QF.write_text(json.dumps([x | {"note": "meanwhile"} if x["id"] == "d" else x for x in json.loads(QF.read_text())])) and f"https://instagram.com/reel/{I.pm.IG}"
    I.C.link_is_in = lambda link: True; QF = I.C.STATE / "post_queue.json"
    out = io.StringIO(); sys.argv = ["x"]
    with contextlib.redirect_stdout(out):
        code = I.main()
    q = {x["id"]: x["instagram"] for x in json.loads((I.C.STATE / "post_queue.json").read_text())}
    assert sent == [("1", "SECRET-new"), ("2", "SECRET-2")] and code == 3 and "new key needed: foldablehomeclipshq" in out.getvalue() and "SECRET-" not in out.getvalue(), (sent, code, out.getvalue())
    assert json.loads((I.C.STATE / "ig_keys.json").read_text()) == sorted(json.loads(I.KEYS.read_text()))      # names only, so that everybody sees which pages can post
    assert "meanwhile" in QF.read_text(), "what somebody else wrote into the queue during the post must stay"
    assert q["a"].endswith("/1") and q["b"] == "ready" and q["e"].endswith("/2") and q["c"] == "ready" and q["d"] == "no" and noted == ["instagram"] * 2, q
    assert [x["id"] for x in json.loads((I.C.STATE / "submit_queue.json").read_text())] == ["a_ig", "e_ig"]
# since 1 Jan 2027 Meta gives keys that do not end and work on another address (scripts/ig_connect.py)
seen_ = []; I.pm.call = lambda *k, **q: seen_.append(k) or {"access_token": "new"}; old_ = "2026-01-01T00:00:00+00:00"; ks = {"never": {"token": "T", "user_id": "9", "made": old_, "host": "https://graph.facebook.com", "ends": False}, "sixty": {"token": "T", "user_id": "8", "made": old_}}; I.save = lambda keys: None
assert I.renew(ks, I.datetime.now(I.timezone.utc)) == [] and len(seen_) == 1 and ks["never"]["token"] == "T" and ks["sixty"]["token"] == "new", (seen_, ks)
I.C.video, I.C.note, I.pm.post_instagram = lambda x: "film", lambda *k: None, lambda film, caption: I.pm.G; r_ = {"id": "x", "caption": "c", "campaign": "c"}
assert I.post("never", ks["never"], r_, I.datetime.now(I.timezone.utc))["url"].startswith("https://graph.facebook.com/v") and I.post("sixty", ks["sixty"], r_, I.datetime.now(I.timezone.utc))["url"].startswith("https://graph.instagram.com/v")
print("PROVEN")
