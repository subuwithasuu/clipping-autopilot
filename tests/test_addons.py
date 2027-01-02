"""The add-ons: right answers on made-up numbers, nothing sent, nothing posted, nothing outside a temporary folder."""
import datetime as dt
import json
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "addons"), str(ROOT)]
import custom_zip_editor as Z
import growth_iterator as G
import submission_manager as M
import supervisor
import sync_portable as P
import viral as V
from core import db

T = Path(tempfile.mkdtemp()); NOW = dt.datetime(2026, 12, 27, 12, tzinfo=dt.timezone.utc)
assert V.subject("Parrot (shark tank episodes) | $3") == "shark tank" and V.subject("Pokemon Clipping !") == "Pokemon"
assert V.FOREIGN.search("Shark Tank India") and not V.FOREIGN.search("Shark Tank’s funniest pitch… 😂 Pokémon")
t = V.talk([{"text": "The fridge costs too much money", "like_count": 9, "author": "someone"}, {"text": "fridge", "like_count": 1}]); assert t["top"] == ["The fridge costs too much money"] and "someone" not in json.dumps(t)

assert [G.state(v) for v in ([5, 6], [0, 3, 0, 4], [659, 347, 1, 2, 1, 5], [60, 80, 90], [300, 200, 400])] == ["too new to say", "never shown", "shown at first, then stopped", "weak", "alive"]
ps = [{"url": f"u{p}{i}", "page": p, "platform": "youtube", "campaign": "x", "title": f"Card number {i} real price", "at": NOW - dt.timedelta(days=5 - i), "secs": 20, "views": v} for p, vs in (("a", [659, 347, 1, 2]), ("b", [257, 1, 2, 1])) for i, v in enumerate(vs)]
one = G.plan(ps, {}, NOW); kinds = {k: v["order"][:4] for k, v in one["pages"].items()}; assert kinds == {"youtube @a": "ONE ", "youtube @b": "REST"}, kinds       # two sick sisters, two medicines
two = G.plan(ps, one, NOW + dt.timedelta(days=2)); assert two["pages"]["youtube @b"]["order"] == one["pages"]["youtube @b"]["order"]                               # the date does not run away
assert G.plan(ps, one, NOW + dt.timedelta(days=5))["pages"]["youtube @b"]["order"].startswith("ONE A DAY")
G.CFG["paused"] = ["x"]; stop = G.plan(ps + [{**ps[0], "page": "good", "views": 900, "at": NOW - dt.timedelta(days=n)} for n in (4, 3, 2)], one, NOW)
assert {v["order"][:5] for v in stop["pages"].values()} == {"STOP:"} and len(stop["pages"]) == 3 and stop["tests"] == {}, stop["pages"]      # a campaign the owner ended: every page of it, a good one too, and no more trials
G.CFG["paused"] = []
why = " ".join(a for _, a, _ in G.reasons(ps, {})); assert "5 of 8 posts" in why and "had a twin" in why, why

assert [M.kind_of(n)[0] for n in ("please add the hashtag", "music too loud", "the font is too small", "make it shorter", "boring start")] == ["caption", "sound", "text", "length", "clip"]
c = db.open_db(T / "a.db"); M.STATE = M.DATA = T; M.TALK = T / "talk.json"; M.rules = lambda _n: {"campaign": {"name": "Brand"}}
for i, parent, st, note in (("a", None, "brand_changes", "brand: music too loud"), ("a-r", "a", "queued", "")):
    db.put(c, "reels", {"id": i, "campaign": "x", "status": st, "note": note, "parent": parent, "board": json.dumps({"clip": {"src": "s"}}), "created": db.now(), "changed": db.now()})
assert M.owed(c) == [] and M.revise(c, db.rows(c, "SELECT * FROM reels WHERE id='a'")[0]) == ""                              # not at the brand yet: no message. Cut again once, not for ever
(T / "draft_queue.json").write_text(json.dumps([{"id": "a-r", "status": "submitted"}])); assert [x["text"] for x in M.owed(c)] == [M.message("the sound")]
M.TALK.write_text(json.dumps({"a-r": {"how": "sent"}})); assert M.owed(c) == []

ask, base = "Please send a screen recording of your audience analytics", {"campaign_id": "c", "campaign": "Brand", "reason": "", "ref": "r9", "status": "pending"}
ts = [{"id": "t1", "campaign_id": "c", "campaign": "Brand", "theirs": True, "count": 2, "at": "2026-12-27T10:00:00Z", "text": ask, "ref": "r1", "submission": "s1", "platform": "youtube", "url": "https://www.youtube.com/watch?v=AAAAAAAAAAA"}]
po = [{**base, "id": "s1", "platform": "youtube", "page": "a", "url": "https://youtube.com/shorts/AAAAAAAAAAA", "views": 5, "status": "rejected", "reason": "We need to check your demographics"}, {**base, "id": "s2", "platform": "instagram", "page": "b", "url": "https://www.instagram.com/reel/B1/", "views": 9},
      {**base, "id": "s3", "platform": "instagram", "page": "b", "url": "https://www.instagram.com/reel/B2/", "views": 50}, {**base, "id": "s4", "platform": "facebook", "page": "f", "url": "https://www.facebook.com/reel/77", "views": 1}, {**base, "id": "s5", "campaign_id": "other", "platform": "youtube", "page": "z", "url": "https://youtu.be/ZZZZZZZZZZZ", "views": 999}]
keys = lambda *a: [x["key"] for x in M.wanted(*a)]
assert keys(ts, po, {}) == ["stats:t1:2026-12-27T10:00:00Z"] and keys([], po, {}) == ["stats:s1"]                                  # asked in the chat, or in the rejection before there is a chat; never both for one clip
assert keys([{**ts[0], "theirs": False}], [], {}) == [] == keys([{**ts[0], "text": "Great clip, your audience will love it"}], [], {})  # our own last word, and a kind word, are no request
ids = lambda **k: sorted(p["id"] for p in M.clips({**ts[0], **k}, po)); assert ids() == ["s1"] and ids(url="") == ["s1", "s3", "s4"] and ids(url="", text=ask + " from Instagram and Facebook") == ["s3", "s4"] and ids(url="https://youtu.be/unknown0000") == []
go = lambda: (M.answer(c, ts, done), M.tell(c, done))[0]                                                                         # as the job does it
sent, mails = [], []; M.POSTS = T / "posts.json"; M.POSTS.write_text(json.dumps({"posts": po})); M.mailer.alert = lambda _c, key, subject, lines, dry=False: mails.append(subject)
M.subprocess.run = lambda *a, **k: type("R", (), {"stdout": 'RESULT {"files": ["/x/film.mp4", "/x/1.png"]}'})(); M.browser = lambda todo, really=True: sent.append(todo[0]) or {"how": {todo[0]["id"]: "sent"}}
(T / "campaigns").mkdir(exist_ok=True); (T / "campaigns" / "joined.json").write_text(json.dumps({"campaigns": {"c": {"brand": "Brand Inc"}}}))
done = {}; (T / "brand_stats.json").unlink(missing_ok=True); assert go() == "statistics for Brand: sent" and sent[0]["brand"] == "Brand Inc" and "s1" in sent[0]["text"] and sent[0]["thread"] == "t1" and sent[0]["files"] == ["/x/film.mp4", "/x/1.png"] and mails == ["I sent your statistics to Brand"]
assert go() == "" and len(sent) == 1                                                                             # once
M.browser = lambda todo, really=True: sent.append(todo[0]) or {"how": {todo[0]["id"]: "not sure it went out"}}
done = {}; (T / "brand_stats.json").unlink(missing_ok=True); go(); assert go() == "" and len(sent) == 2 and mails[-1].endswith("please send them")     # in doubt: you, not the same message twice
M.subprocess.run = lambda *a, **k: type("R", (), {"stdout": 'RESULT {"why": "signed out"}'})()
done = {}; (T / "brand_stats.json").unlink(missing_ok=True); n = len(mails); go(); assert len(mails) == n and go() and len(mails) == n + 1 and len(sent) == 2      # no recording: one more try, then a mail, and nothing to the brand
out = ["file"]; M.mailer.alert = lambda _c, key, subject, lines, dry=False: mails.append(subject) or out[0]
M.subprocess.run = lambda *a, **k: type("R", (), {"stdout": 'RESULT {"files": ["/x/film.mp4"]}'})(); M.browser = lambda todo, really=True: sent.append(todo[0]) or {"how": {todo[0]["id"]: "sent"}}
done = {}; (T / "brand_stats.json").unlink(missing_ok=True); go(); n = len(mails); assert "mail" in json.loads(M.TALK.read_text())["stats:t1:2026-12-27T10:00:00Z"]                  # the mail to you did not go out: it stays noted
out[0] = "sent"; go(); assert len(mails) == n + 1 and len(sent) == 3 and "mail" not in json.loads(M.TALK.read_text())["stats:t1:2026-12-27T10:00:00Z"]; go(); assert len(mails) == n + 1      # next time it goes out, once, and the brand hears nothing twice
quiet = [{**ts[0], "theirs": False}]; done = {}; (T / "brand_stats.json").unlink(missing_ok=True); n = len(sent); book = {"stats:t1:2026-12-27T10:00:00Z": {"thread": "t1", "asked": "2026-12-27T10:00:00Z", "how": "sent", "audience": True, "tries": 1}, "stats:s1": {"thread": "", "asked": "", "how": "sent", "audience": False, "tries": 1}}
(T / "brand_stats.json").write_text(json.dumps(book)); M.answer(c, quiet, done); assert len(sent) == n + 1 and sent[-1]["thread"] == "t1"; M.answer(c, quiet, done); M.answer(c, quiet, done); assert len(sent) == n + 1      # the server sent the numbers while the Mac was closed: only the audience page is left for here, once
assert any(k.startswith("stats:t1") and "audience" in k for k in json.loads((T / "brand_stats.json").read_text()))                       # and the server learns of it
M.whop = lambda campaign: "house"; M.RECORDED = T / "rec.json"; w = []; M.to_whop = lambda brand, text, files: w.append((brand, text, files)) or "sent"; n = len(sent); d2 = {}; M.answer(c, [{**ts[0], "at": "2027-01-02T04:48:00Z"}], d2)
assert w[0][0] == "house" and w[0][2] and "s1" in w[0][1] and len(sent) == n + 1 and not sent[-1]["files"] and "Whop support chat" in sent[-1]["text"] and json.loads(M.RECORDED.read_text())["Brand"] == {"youtube a": db.now()[:10]}, (w, sent[-1])      # a brand that wants it on Whop: the files go there, the short word stays here
M.to_whop = lambda *a: "not signed in to Whop"; n = len(sent); d2 = {}; M.answer(c, [{**ts[0], "at": "2027-01-02T04:49:00Z"}], d2); assert len(sent) == n and next(iter(d2.values()))["how"] == "not signed in to Whop"      # then nothing is said that is not true
import subprocess as _s; M.subprocess = _s
import stats as ST
assert ST.PRIVATE.search("me.you@mail.com") and ST.PRIVATE.search("Estimated revenue") and not ST.PRIVATE.search("Your channel @pokeprice 60.2%") and ST.window("youtube", "scalemindsetdaily")[1] == 9226

with zipfile.ZipFile(T / "bad.zip", "w") as z:
    [z.writestr(n, b"x") for n in ("../../evil.mp4", "run.sh", "__MACOSX/._a.mp4", "ok/one clip.mp4", "brief.txt")]
got = Z.unpack(T / "bad.zip", T / "in"); assert sorted(p.name for p in got) == ["000_evil.mp4", "001_brief.txt", "002_one-clip.mp4"] and all(p.parent == T / "in" for p in got) and not (T.parent / "evil.mp4").exists(), got
V.model = lambda *_a, **_k: {"hook": "Free money now", "cuts": [{"file": 99, "in": 0, "secs": 2}, {"file": 0, "in": 500, "secs": 60, "motion": "spin"}]}
line = Z.timeline([(Path("a.mp4"), 5.0), (Path("b.png"), 0.0)], "This card is rare."); assert line["hook"] == "This card is rare" and sum(x["secs"] for x in line["cuts"]) >= 15 and all(x["in"] + x["secs"] <= 5.01 for x in line["cuts"] if x["file"] == 0), line

assert P.KEYS.search(b"x = 'gsk_" + b"a" * 30) and not P.KEYS.search(b"task-list and desk-top") and ".env*" in P.SKIP and "/data" in P.SKIP
(T / "ad").mkdir(); (T / "ad" / "bad.py").write_text("\nJOB = ('bad', 5)\nraise ValueError('x')\n"); (T / "ad" / "good.py").write_text("\nJOB = ('good', 5)\ndef job(c): return 'hi'\n")
assert supervisor.addons(T / "ad") == {"good": 5} and supervisor.JOBS.pop("good")(None) == "hi"
real = supervisor.addons(ROOT / "addons"); assert real == {"scout": 1440, "drops": 10, "iterate": 60, "resume": 15, "revise": 60, "portable": 720}, real
from core import clip_miner as CM
said = ["Cause girl I want you right now", "It sold for like $500K dude", "That card is a pop 6"]
CM.campaigns.sources, CM.campaigns.unheard, CM.campaigns.used, CM.campaigns.words_file = lambda _n: [Path("a.mp4")], lambda _n: [], lambda *_a: [], lambda _s: None
CM.SA.moments = lambda *_a: [{"text": x, "score": 5} for x in said]
CM.rules = lambda _n: {"clip": {"on_topic": ["card"]}}; assert [m["text"] for m in CM.pool(c, "x")] == said[1:]                  # a song in the stream is no clip about cards
CM.rules = lambda _n: {}; assert len(CM.pool(c, "x")) == 3
print("PROVEN")
