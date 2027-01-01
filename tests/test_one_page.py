#!/usr/bin/env python3
"""The Mac and the server post on the same page, and neither sees the other's files in time: GitHub's list of post runs decides. Nothing is posted, nothing is asked from GitHub."""
import contextlib, io, json, shutil, sys, tempfile, types
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
sys.modules["brain"] = types.SimpleNamespace(close=lambda *_a: None, log=lambda *_a, **_k: None)
import post_next as P  # noqa: E402
import yaml  # noqa: E402

with tempfile.TemporaryDirectory() as t:
    P.ROOT, P.STATE = Path(t), Path(t) / "state"
    for d in ("config", "state", "campaigns/boxabl", "work"):
        (Path(t) / d).mkdir(parents=True)
    for n in ("growth.yaml", "pipeline.yaml"):
        shutil.copy(R / "config" / n, Path(t) / "config")
    (Path(t) / "config/autopilot.yaml").write_text("posting: true\n")
    (Path(t) / "config/posting.yaml").write_text(yaml.safe_dump({"schedule": {"timezone": "UTC", "windows": ["00:00-23:59"], "max_posts_per_day_per_account": 5, "min_gap_minutes": 288}}))
    out, runs = [], []
    P.gh = lambda *a, **_k: json.dumps(runs) if a[:2] == ("run", "list") else ""
    P.post_meta = lambda item: out.append(item["id"]) or {}
    ago = lambda h, end="success": {"createdAt": (datetime.now(timezone.utc) - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ"), "conclusion": end}

    def post(*found):
        (P.STATE / "post_queue.json").write_text(json.dumps([{"id": "a", "campaign": "boxabl", "status": "mac_approved", "file": "a.mp4", "caption": "x"}]))
        out.clear(); runs[:] = found; sys.argv = ["post_next.py", "--mac"]
        with contextlib.redirect_stdout(io.StringIO()):
            P.main()
        return list(out)

    assert post(ago(1)) == [], "the server posted an hour ago"
    assert post(ago(0.02, "")) == [], "the server is posting right now"
    assert post(ago(6)) == ["a"] and post() == ["a"]
    assert post(ago(1, "failure"), ago(6)) == ["a"], "a post that failed takes no room"

    # one page, one subject: no Pokemon reel on the house page, no headline twice, the reels in the winners' form before the old ones
    (Path(t) / "config/channels.yaml").write_text("meta_page: {campaigns: [boxabl]}")
    (Path(t) / "campaigns/boxabl/posted.csv").write_text("platform,url,posted_at,clip_id,hook_text\ninstagram,u,2026-01-01T00:00:00Z,old1,Inside the MEGA-factory\n")
    row = lambda i, camp="boxabl", **k: {"id": i, "campaign": camp, "status": "ready", "file": "a.mp4", "caption": "x", "hook": i, **k}  # noqa: E731
    queue = [row("poke", "pokemon-clipping", status="approved"), row("again", hook="INSIDE THE MEGA FACTORY"), row("old", hook="A bed in a box"), row("new", status="approved", hook_style="recipe")]
    runs[:] = []; took = []
    for _ in range(3):
        (P.STATE / "post_queue.json").write_text(json.dumps(queue)); out.clear(); sys.argv = ["post_next.py"]
        with contextlib.redirect_stdout(io.StringIO()):
            P.main()
        took += out; queue = [x for x in queue if x["id"] not in out]
    assert took == ["new", "old"], took
    # a reel that is on YouTube already still goes to Instagram and Facebook
    (Path(t) / "campaigns/boxabl/posted.csv").write_text("platform,url,posted_at,clip_id,hook_text\nyoutube,u,2026-01-01T00:00:00Z,both,both\ninstagram,u,2026-01-01T00:00:00Z,was,was\n")
    (P.STATE / "post_queue.json").write_text(json.dumps([row("was", status="approved"), row("both", status="approved", youtube="https://y")])); out.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        P.main()
    assert out == ["both"], out

    # the night of 31 Dec 2026: one Parrot reel went out five times. It was marked as posted by hand, without links; the retry for Instagram took it, posted, and broke off before it was saved
    PQ = P.STATE / "post_queue.json"; read = lambda: {x["id"]: x for x in json.loads(PQ.read_text())}  # noqa: E731
    def run(answer):
        def meta(item):
            out.append((item["id"], item.get("only")))
            if isinstance(answer, Exception):
                raise answer
            return dict(answer)
        (Path(t) / "campaigns/boxabl/posted.csv").write_text("platform,url,posted_at,clip_id,hook_text\n")      # the day's pace is not what is tested here
        P.post_meta = meta; out.clear(); sys.argv = ["post_next.py"]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.suppress(OSError):
            P.main()
        return list(out)
    by_hand = row("hand", "parrot-finance", status="posted", youtube="https://y", note="posted by hand")
    PQ.write_text(json.dumps([by_hand, row("next", status="approved")])); assert run({"instagram": "i", "facebook": "f"}) == [("next", None)] and read()["next"]["status"] == "posted" and "links" not in read()["hand"]
    PQ.write_text(json.dumps([row("half", status="posted", links={"facebook": "f"})])); assert run({"instagram": "i"}) == [("half", "ig")] and read()["half"]["links"] == {"facebook": "f", "instagram": "i"} and run({}) == []      # the real use of the retry still works
    # whatever breaks off after the post: the same reel is never posted a second time, the next one goes on
    PQ.write_text(json.dumps([row("one", status="approved"), row("two", status="approved")])); assert run(OSError("gone")) == [("one", None)] and run({"instagram": "i", "facebook": "f"}) == [("two", None)]
    assert read()["one"]["status"] == "post_failed" and "look" in read()["one"]["note"] and "trying" not in read()["two"], read()
    PQ.write_text(json.dumps([row("half", status="posted", links={"facebook": "f"})])); assert [len(run(OSError("gone"))) for _ in range(3)] == [1, 0, 0]
print("PROVEN")
