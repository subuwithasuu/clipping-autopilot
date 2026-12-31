"""Every link goes to Content Rewards right after the post: also when the YouTube step breaks off after publishing, when a reel is noted by hand, and for Facebook."""
import argparse
import datetime as dt
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT)]
T = Path(tempfile.mkdtemp())
if sys.argv[1:] == ["youtube"]:                                   # needs the Python of the browser scripts
    import window
    import youtube_backfill as B
    (T / "config").mkdir(); (T / "config" / "autopilot.yaml").write_text("youtube_studio_upload: true\n"); (T / "work" / "release").mkdir(parents=True); (T / "state").mkdir()
    (T / "work" / "release" / "r1.mp4").write_bytes(b"x")
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (T / "state" / "post_queue.json").write_text(json.dumps([{"id": "r1", "status": "posted", "campaign": "x", "caption": "Hello", "links": {"instagram": "i"}, "posted_at": now}]))
    B.ROOT, B.STATE, B.by_hand, B.allowed, B.yt_caption, B.uploaded_today = T, T / "state", lambda: set(), lambda *_: True, lambda _x: "Hello there", lambda: 0
    window.inside = lambda *_: True
    B.subprocess.run = lambda *a, **k: subprocess.CompletedProcess(a, 1, "", "Studio broke off")
    seen, sent = iter(["", "", "https://youtube.com/shorts/abcdefghijk"]), []
    B.on_channel, B.record, B.time.sleep, sys.argv = lambda _t: next(seen, ""), lambda x, link: (sent.append((x["id"], link)), Q.write_text(json.dumps([*json.loads(Q.read_text()), {"id": "new", "status": "asked"}]))), lambda _s: None, ["x"]
    Q = T / "state" / "post_queue.json"; B.main(); assert sent == [("r1", "https://youtube.com/shorts/abcdefghijk")], sent
    assert [(x["id"], x.get("yt_tries")) for x in json.loads(Q.read_text())] == [("r1", 1), ("new", None)], "a reel queued while the upload ran must stay (two were lost on 31 December)"
else:
    from core import approval as A
    from core import db, publisher as P
    c = db.open_db(T / "a.db"); P.ROOT = P.STATE = T; P.switch = lambda _n: True; (T / "campaigns" / "x").mkdir(parents=True)
    db.put(c, "reels", {"id": "r2", "campaign": "x", "status": "queued", "headline": "h", "caption": "c", "created": db.now(), "changed": db.now()})
    calls = []; P.submit = lambda _c: calls.append(json.loads((T / "submit_queue.json").read_text())) or "link of r2 is on Content Rewards"; P.to_post = lambda _c: 0; A.db.open_db = lambda *_: c
    urls = ["https://www.instagram.com/reel/AAAAAAAAAAA/", "https://youtube.com/shorts/abcdefghijk", "https://www.facebook.com/reel/123456789012345/"]
    sys.argv = ["x", "--posted", "r2", *urls]; assert A.main() == 0
    assert calls and calls[0][0]["links"] == dict(zip(("instagram", "youtube", "facebook"), [u.rstrip("/") for u in urls])), calls
print("PROVEN")
