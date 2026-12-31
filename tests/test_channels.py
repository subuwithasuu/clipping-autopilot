#!/usr/bin/env python3
"""YouTube posting from the server: one reel per channel and window, each reel and each headline only once, the right key, a dead key or a failed upload stops nobody else. Nothing is uploaded."""
import contextlib, io, json, shutil, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import channels as C  # noqa: E402
import yaml  # noqa: E402

UTC = timezone.utc
sched = {"timezone": "America/New_York", "windows": ["07:30-09:30", "12:00-14:00", "17:00-19:00"]}
at = lambda h, m=0: datetime(2026, 12, 31, h + 5, m, tzinfo=UTC)          # New York time
late = 75
assert C.window_start(sched, at(6)) is None and C.window_start(sched, at(8)).hour == 7
assert not C.due("a", sched, 3, [], at(6)) and C.due("a", sched, 3, [], at(9, 0))
assert not C.due("a", sched, 3, [{"channel": "a", "at": at(8).isoformat()}], at(9, 0)), "one per window"
assert C.due("a", sched, 3, [{"channel": "b", "at": at(8).isoformat()}, {"channel": "a", "at": at(8).isoformat()}], at(13, 20))
assert not C.due("a", sched, 3, [{"channel": "a", "at": (at(13, 20) - timedelta(hours=h)).isoformat()} for h in (5, 10, 20)], at(13, 20)), "three in 24 hours are enough"

with tempfile.TemporaryDirectory() as t:
    T = Path(t); C.ROOT, C.STATE = T, T / "state"
    real, handed = C.link_is_in, []; C.link_is_in = lambda link: handed.append((link, len(json.loads((T / "state/submit_queue.json").read_text())))) or True
    for d in ("config", "state", "campaigns/boxabl", "campaigns/pokemon", "secrets"):
        (T / d).mkdir(parents=True)
    (T / "config/posting.yaml").write_text(yaml.safe_dump({"schedule": {"timezone": "UTC", "windows": ["00:00-23:59"]}}))
    (T / "config/channels.yaml").write_text(yaml.safe_dump({"per_day": 3, "youtube": {"waits": {"key": "k0", "new": True, "campaigns": ["boxabl"]}, "one": {"key": "k1", "campaigns": ["boxabl"]}, "two": {"key": "k2", "campaigns": ["boxabl"]}, "three": {"key": "k3", "campaigns": ["pokemon"]}}}))
    reel = lambda i, hook, camp="boxabl", **k: {"id": i, "campaign": camp, "hook": hook, "caption": f"{hook}. More @boxabl", "file": f"{i}.mp4", "status": "ready", "youtube": "ready", **k}
    old = {**reel("old", "Old pile"), "youtube": ""}; old.pop("youtube")
    q = [old, reel("a", "They dropped a car on it"), reel("b", "they dropped a CAR on it!"), reel("c", "It folds"), reel("p", "Pikachu", "pokemon")]
    sent, C.public, C.due = [], lambda v: True, lambda name, s, n, done, now: not any(p["channel"] == name for p in done)
    [(T / f"{x['id']}.mp4").write_bytes(b"") for x in q]

    def send(f, title, desc, token_path=None):
        if token_path.name == "k3":
            raise RuntimeError("invalid_grant: Token has been expired or revoked.")
        if Path(f).stem == "c" and not sent[1:]:
            sent.append("c failed"); raise OSError("cut off")
        sent.append((Path(f).stem, token_path.name, title)); return {"id": "vid" + Path(f).stem, "snippet": {"channelTitle": token_path.name}}
    C.yt = type("Y", (), {"send": staticmethod(send)})

    def run(*flags):
        (T / "state/post_queue.json").write_text(json.dumps(q)); sys.argv = ["channels.py", *flags]; out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = C.main()
        q[:] = json.loads((T / "state/post_queue.json").read_text()); return code, out.getvalue()

    (T / "config/autopilot.yaml").write_text("youtube_channels: false\n")
    assert run()[0] == 0 and not sent, "the switch is off"
    (T / "config/autopilot.yaml").write_text("youtube_channels: true\n")
    assert run("--dry-run")[0] == 0 and not sent and not (T / "state/channel_posts.json").exists()
    code, said = run()
    assert sent == [("a", "k1", "They dropped a car on it."), "c failed"], sent                 # b has the headline of a: left out. c failed: tried again next time. The old pile is never touched
    assert code == 3 and "sign in again: three" in said and [x.get("youtube") for x in q] == [None, "https://www.youtube.com/shorts/vida", "ready", "ready", "ready"], (code, said, q)
    code, said = run()
    assert sent[-1][:2] == ("c", "k2") and len(sent) == 3
    links = json.loads((T / "state/submit_queue.json").read_text())
    assert handed == [(x["id"], i + 1) for i, x in enumerate(links)] and links, handed               # each link goes in right after its own post, before the next channel posts
    Q, waits, runs = T / "state/submit_queue.json", [], []; C.time.sleep = waits.append
    def fake(good_at):
        def run(*a, **k):
            runs.append(1); Q.write_text(json.dumps([{"id": "z_yt", "status": "done" if len(runs) >= good_at else "urgent"}])); return type("R", (), {"stdout": "", "stderr": ""})
        return run
    C.subprocess = type("S", (), {"run": staticmethod(fake(2)), "TimeoutExpired": TimeoutError}); assert real("z_yt") and len(runs) == 2 and sum(waits) < 120, (runs, waits)      # failed once: tried again within two minutes
    runs.clear(); C.subprocess.run = staticmethod(fake(9)); assert not real("z_yt") and len(runs) == 3                                                                     # never in: no more posts
    Q.write_text(json.dumps(links))
    assert [(x["id"], x["links"]["youtube"][-4:], x["status"]) for x in links] == [("a_yt", "vida", "pending"), ("c_yt", "vidc", "pending")]
    assert (T / "campaigns/boxabl/posted.csv").read_text().count("youtube,") == 2 and len(json.loads((T / "state/channel_posts.json").read_text())) == 2
cfg = yaml.safe_load((R / "config/channels.yaml").read_text())
assert len({c["key"] for c in cfg["youtube"].values()}) == len(cfg["youtube"]), "every channel has its own key"
print("PROVEN")
