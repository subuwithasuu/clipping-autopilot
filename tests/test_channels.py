#!/usr/bin/env python3
"""YouTube posting from the server: one reel per channel and window, each reel and each headline only once, the right key, a dead key or a failed upload stops nobody else. Nothing is uploaded."""
import contextlib, csv, io, json, shutil, sys, tempfile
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
late = [{"channel": "a", "at": (at(13, 20) - timedelta(hours=h)).isoformat()} for h in (23.99, 15, 4.5)]      # yesterday's post in this window was 30 seconds later than now: waiting a full 24 hours pushed every post back until it fell out of its window (4 of 36 lost in 12 days)
assert C.due("a", sched, 3, late, at(13, 20)), "the same window of yesterday does not count"
# 2 Jan 2027: five of six channels were shown to nobody and used up 15 reels a day. Such a channel tries one reel a day, in the first window, and is back at three as soon as one is shown
state_, C.STATE = C.STATE, Path(tempfile.mkdtemp()); u = lambda i: f"https://www.youtube.com/shorts/{i * 11}"                                # noqa: E731
mine = [{"channel": "a", "url": u(k), "at": (at(13) - timedelta(hours=h)).isoformat()} for k, h in (("x", 33), ("y", 23), ("z", 1))]
seen = lambda *v: (C.STATE / "metrics.csv").write_text("platform,url,hours_since_post,views\n" + "".join(f"youtube,{u(k)},{h},{n}\n" for k, h, n in v))      # noqa: E731
assert not C.unseen("a", mine), "no numbers yet: nobody is stuck"
seen(("x", 8, 0), ("y", 2, 0), ("y", 9, 3), ("z", 1, 0)); assert C.unseen("a", mine) and not C.unseen("b", mine)                                # z is too young to say anything
seen(("x", 8, 0), ("y", 9, 3), ("y", 12, 340)); assert not C.unseen("a", mine), "shown after all"
seen(("x", 8, 900), ("y", 9, 0)); assert not C.unseen("a", mine), "one weak reel is no stuck channel"
assert [x["id"] for x in C.line([{"id": 1}, {"id": 2, "first": 2}, {"id": 3, "first": 1}, {"id": 4, "first": 1, "yt_fails": 1}], "yt_fails")] == [3, 2, 1, 4]
assert C.first_window(sched, at(8)) and not C.first_window(sched, at(13)) and not C.first_window(sched, at(18))
C.STATE = state_
import post_next as N  # noqa: E402
root_, N.ROOT = N.ROOT, Path(tempfile.mkdtemp()); (N.ROOT / "campaigns/c").mkdir(parents=True); (N.ROOT / "config").mkdir(); (N.ROOT / "config/pipeline.yaml").write_text("{}"); (N.ROOT / "campaigns/c/posted.csv").write_text("platform,posted_at\n" + "".join(f"instagram,{p['at']}\n" for p in late)); assert N.posts_today(at(13, 20), "c")[0] == 2
state_, N.STATE = N.STATE, N.ROOT / "state"; N.STATE.mkdir(); (N.ROOT / "campaigns/c/posted.csv").write_text("platform,posted_at,url\n" + "".join(f"instagram,{p['at']},https://i/{k}\n" for k, p in enumerate(late))); (N.STATE / "ig_posts.json").write_text(json.dumps([{"url": "https://i/2"}]))
assert N.posts_today(at(13, 20), "c")[0] == 1, "what the campaign's other Instagram page posted is not counted for @scalemindsetdaily (2 Jan 2027: it skipped its Boxabl reel for that)"; N.ROOT, N.STATE = root_, state_

with tempfile.TemporaryDirectory() as t:
    T = Path(t); C.ROOT, C.STATE = T, T / "state"
    real, handed = C.link_is_in, []; C.link_is_in = lambda link: handed.append((link, len(json.loads((T / "state/submit_queue.json").read_text())))) or True
    for d in ("config", "state", "campaigns/boxabl", "campaigns/pokemon", "secrets"):
        (T / d).mkdir(parents=True)
    (T / "config/posting.yaml").write_text(yaml.safe_dump({"schedule": {"timezone": "UTC", "windows": ["00:00-23:59"]}}))
    (T / "config/channels.yaml").write_text(yaml.safe_dump({"per_day": 3, "youtube": {"waits": {"key": "k0", "new": True, "campaigns": ["boxabl"]}, "one": {"key": "k1", "handle": "one-x1", "video": "v1", "campaigns": ["boxabl"]}, "two": {"key": "k2", "campaigns": ["boxabl"]}, "three": {"key": "k3", "campaigns": ["pokemon"]}}}))
    reel = lambda i, hook, camp="boxabl", **k: {"id": i, "campaign": camp, "hook": hook, "caption": f"{hook}. More @boxabl", "file": f"{i}.mp4", "status": "ready", "youtube": "ready", **k}
    old = {**reel("old", "Old pile"), "youtube": ""}; old.pop("youtube")
    q = [old, reel("a", "They dropped a car on it"), reel("b", "they dropped a CAR on it!"), reel("c", "It folds"), reel("p", "Pikachu", "pokemon")]
    due_, win_ = C.due, C.window_start
    sent, C.public, C.due = [], lambda v: True, lambda name, s, n, done, now: not any(p["channel"] == name for p in done)
    [(T / f"{x['id']}.mp4").write_bytes(b"") for x in q]

    def send(f, title, desc, token_path=None):
        if token_path.name == "k3":
            raise RuntimeError("invalid_grant: Token has been expired or revoked.")
        if Path(f).stem == "c" and not sent[1:]:
            sent.append("c failed"); raise OSError("cut off")
        f_q = T / "state/post_queue.json"; f_q.write_text(json.dumps([x | {"note": "written by somebody else meanwhile"} if x["id"] == "old" else x for x in json.loads(f_q.read_text())]))
        sent.append((Path(f).stem, token_path.name, title)); return {"id": "vid" + Path(f).stem, "snippet": {"channelTitle": token_path.name}}
    foreign, looked = set(), []
    C.yt = type("Y", (), {"send": staticmethod(send), "wrong_channel": staticmethod(lambda key, handle, video: looked.append((key.name, handle, video)) or ("the key belongs to another channel" if key.name in foreign else ""))})

    def run(*flags):
        (T / "state/post_queue.json").write_text(json.dumps(q)); sys.argv = ["channels.py", *flags]; out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = C.main()
        q[:] = json.loads((T / "state/post_queue.json").read_text()); return code, out.getvalue()

    (T / "state/cr_sign_in.json").write_text(json.dumps({"youtube": ["one-x1"], "instagram": ["page"]})); assert C.signed_out("youtube", "one-x1") and C.signed_out("instagram", "page") and not C.signed_out("youtube", "page") and not C.signed_out("instagram", "one-x1")      # no link of such a page is taken, so nothing is posted there
    (T / "config/autopilot.yaml").write_text("youtube_channels: true\n"); out_ = run("--dry-run")[1]; (T / "state/cr_sign_in.json").unlink(); assert " on one\n" not in out_ and " on one\n" in run("--dry-run")[1], out_
    # YouTube refuses a channel for a while (its own daily limit, for example): no reel is used up, the next try takes another one, after three refusals the owner hears of it
    (T / "config/autopilot.yaml").write_text("youtube_channels: true\n"); keep_ = (C.pick, C.post, [dict(x) for x in q]); tried_ = []; cy_ = (T / "config/channels.yaml").read_text(); (T / "config/channels.yaml").write_text("per_day: 3\nyoutube:\n  one: {key: k1, campaigns: [boxabl]}\n")
    def refuse(name, ch, x, now): tried_.append(x["id"]); raise OSError("uploadLimitExceeded")
    C.post = refuse; codes_ = [run()[0] for _ in range(3)]; assert codes_ == [0, 0, 4] and len(set(tried_)) >= 2 and not any(x.get("youtube") == "failed" for x in q) and json.loads((T / "state/yt_fails.json").read_text())["one"]["n"] == 3, (codes_, tried_)
    C.pick, C.post, q[:] = keep_; (T / "config/channels.yaml").write_text(cy_); (T / "state/yt_fails.json").unlink(); sent.clear(); looked.clear()
    # a channel that is shown but idle, because its own brand answers nothing, takes one reel a day of the campaign under "also"; its own reels come first
    keep_ = (C.due, [dict(x) for x in q]); C.due = due_; posts_ = T / "state/channel_posts.json"; (T / "config/channels.yaml").write_text("per_day: 3\nyoutube:\n  idle: {key: k1, campaigns: [parrot], also: [boxabl]}\n"); C.window_start = lambda sched, now: now - timedelta(minutes=80)
    run(); assert [x[0] for x in sent] == ["a"], sent
    d_ = json.loads(posts_.read_text()); d_[0]["at"] = (datetime.now(UTC) - timedelta(hours=5)).isoformat(); posts_.write_text(json.dumps(d_)); run(); assert len(sent) == 1, "one a day"
    q.append(reel("own", "Shark on fire", "parrot")); (T / "own.mp4").write_bytes(b""); run(); assert [x[0] for x in sent] == ["a", "own"], sent
    C.window_start = win_; C.due, q[:] = keep_; (T / "config/channels.yaml").write_text(cy_); posts_.unlink(); [f.unlink() for f in [*T.glob("campaigns/*/posted.csv"), *T.glob("state/submit_queue.json")]]; sent.clear(); looked.clear(); handed.clear()
    (T / "config/autopilot.yaml").write_text("youtube_channels: false\n")
    assert run()[0] == 0 and not sent, "the switch is off"
    (T / "config/autopilot.yaml").write_text("youtube_channels: true\n")
    assert run("--dry-run")[0] == 0 and not sent and not (T / "state/channel_posts.json").exists()
    foreign.update(("k1", "k2", "k3")); code, said = run(); foreign.clear()
    assert code == 3 and not sent and "one" in said and "another channel" in said and [x.get("youtube") for x in q[1:]] == ["ready"] * 4 and ("k1", "one-x1", "v1") in looked, (code, said, sent)      # a key of another channel: nothing goes out, the owner hears it
    (T / "campaigns/boxabl/posted.csv").write_text("platform,url,clip_id\nyoutube,https://y/1,h\ninstagram,https://i/1,a\n"); q.insert(1, reel("h", "Posted by hand long ago"))      # on YouTube already: never again. a was only on Instagram: goes out
    code, said = run(); assert q.pop(1)["youtube"] == "ready"; f = T / "campaigns/boxabl/posted.csv"; f.write_text("".join(x for x in f.read_text().splitlines(True) if "/1,h" not in x and "/1,a" not in x))
    assert q[0].get("note"), "what somebody else wrote into the queue during the upload must stay"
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
with tempfile.TemporaryDirectory() as t:                                # a brand that wants drafts first: only where its yes covers the channel, every other link is refused and earns nothing
    C.ROOT = Path(t); (C.ROOT / "campaigns/shark").mkdir(parents=True); (C.ROOT / "campaigns/shark/rules.yaml").write_text("workflow: {drafts_need_preapproval: true}")
    d, ch = {"id": "d", "campaign": "shark", "hook": "h", "youtube": "ready"}, {"campaigns": ["shark"]}; ok = d | {"cleared": {"youtube": ["four"], "instagram": []}}
    assert C.pick("four", ch, [d], []) is None and C.pick("four", ch, [ok], []) and C.pick("five", ch, [ok], []) is None and C.pick("four", ch, [ok | {"instagram": "ready"}], [], "instagram", "ig_pages") is None
    C.ROOT = R
late = [(p.parent.name, r["clip_id"]) for p in (R / "campaigns").glob("*/posted.csv") for r in csv.DictReader(p.open()) if r.get("posted_at") and not datetime.fromisoformat(r["posted_at"].replace("Z", "+00:00")).tzinfo]
assert not late, f"a post without a time zone stops the daily count of views and the daily mail: {late[:3]}"
import urllib.error  # noqa: E402
import youtube_api_upload as real_yt  # noqa: E402
def says(message, code=403):
    def no(*a, **k):
        raise urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(json.dumps({"error": {"message": message}}).encode()))
    real_yt.urllib.request.urlopen = no; return real_yt.wrong_channel("key", "one", "v1")
keep, real_yt.creds = real_yt.urllib.request.urlopen, lambda login, token_path=None: type("K", (), {"token": "t", "scopes": ["https://www.googleapis.com/auth/youtube.upload"]})
assert says("The authenticated user doesn't have permissions to upload and set custom video thumbnails.") == "" and says("The provided image content is invalid.", 400) == ""
assert "another channel" in says("The thumbnail can't be set for the specified video. The request might not be properly authorized.") and "quota" in says("quota exceeded") and "another channel" not in says("quota exceeded")
real_yt.creds = lambda login, token_path=None: type("K", (), {"token": "t", "scopes": real_yt.SCOPES}); real_yt.urllib.request.urlopen = lambda *a, **k: contextlib.closing(io.BytesIO(b'{"items": [{"snippet": {"customUrl": "@one"}}]}'))
assert real_yt.wrong_channel("key", "One", "") == "" and "@one" in real_yt.wrong_channel("key", "two", ""); real_yt.urllib.request.urlopen = keep
# signing in: channels that cannot post at all come first, a weak one last; a key counts only under the channel's own name
import youtube_sign_in as S  # noqa: E402
tk = Path(tempfile.mkdtemp()); (tk / "b.json").write_text("{}"); cf = {"a": {"weak": True}, "b": {}, "c": {"handle": "C-9x"}, "d": {"new": True}}
assert S.missing(cf, tk) == ["d", "c", "a"] and S.whose("@c-9X", cf) == "c" and S.whose("@stranger", cf) is None
assert [S.pick(n, h) for n, h in ((["las try", "Foldable Home Clips"], "foldablehomeclipshq"), (["Shub", "Poké Price Daily"], "pokepricedailyhq"), (["x", "90s OVA Archive", "Startup Stage Daily"], "90sovaarchive"), (["Maddy", "Pitch Room Daily"], "pitchroomdaily-d7h"), (["Kala"], "dealdeskdaily-w9c"))] == [1, 1, 1, 1, 0]
assert all(S.OWNER.search(t) for t in ("Use your passkey to confirm that it's really you", "Verify it's you", "Enter your password", "2-Step Verification")) and not S.OWNER.search("Scale Mindset Daily Uploader wants access to your Google Account. Select what it can access")      # those pages are the owner's, the program never presses anything there
# the whole evening in one go: the app is still in Testing -> the owner publishes it and presses the button -> the same channel again -> the sentence for Antigravity lies in the clipboard
said, ran, argv, ck = ["testing", "ok"], [], sys.argv, tk / "client.json"; ck.write_text('{"installed": {"project_id": "p"}}')
S.sign_in, S.KEYS, S.yt.CLIENT, sys.argv = (lambda n, c, k: ((tk / f"{n}.json").write_text("{}") if said[0] == "ok" else 0, said.pop(0))[1]), tk, ck, ["x", "pokepricedailyhq"]
S.Window = lambda h: type("Win", (), {"open": lambda self, url: ran.append(((h, url), b""))})()      # the page belongs in the one window whose account made the app
S.say = lambda *a: type("Box", (), {"communicate": lambda self: (b"button returned:It is published, gave up:false", b"")})(); S.subprocess = type("Run", (), {"run": staticmethod(lambda a, **k: ran.append((a, k.get("input", b""))))})
assert S.main() == 1 and not said and ran[0][0] == ("app", "https://console.cloud.google.com/auth/audience?project=p&authuser=0") and [a[0] for a, _ in ran[1:]] == ["pbcopy", "open"] and b"pokepricedailyhq" in ran[1][1] and b"Oracle" in ran[1][1]
said = ["testing"]; S.say = lambda *a: type("Box", (), {"communicate": lambda self: (b"button returned:, gave up:true", b"")})(); sys.argv = ["x", "wrathstageclipshq"]
assert S.main() == 3; sys.argv = argv      # nobody there: stop, no endless circle

# the key under the channel's own name comes first, the older one is used until it is there
was_ = C.ROOT; C.ROOT = Path(tempfile.mkdtemp()); (C.ROOT / "secrets/yt_tokens").mkdir(parents=True); ch_ = {"key": "yt_tokens/9331_old.json"}
assert C.key_of("tube", ch_).name == "9331_old.json"; (C.ROOT / "secrets/yt_tokens/tube.json").write_text("{}"); assert C.key_of("tube", ch_).name == "tube.json"
C.ROOT = was_

print("PROVEN")
