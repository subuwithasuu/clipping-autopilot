"""A brand asks for numbers, the server answers without the Mac (scripts/brand_stats.py). No browser, no network. Run: python tests/test_brand_stats.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import brand_stats as S  # noqa: E402

T = Path(tempfile.mkdtemp()); S.BOOK = T / "book.json"
post = lambda i, pl, url, views, camp="c": {"id": i, "campaign_id": camp, "campaign": "Brand", "platform": pl, "page": "us", "url": url, "views": views, "status": "pending", "reason": "", "ref": ""}
posts = [post("s1", "youtube", "https://www.youtube.com/shorts/AAAAAAAAAAA", 5), post("s2", "youtube", "https://youtube.com/shorts/BBBBBBBBBBB", 9), post("s3", "instagram", "https://www.instagram.com/reel/B1/", 70), post("x", "youtube", "https://youtube.com/shorts/CCCCCCCCCCC", 999, "other")]
thread = lambda text, theirs=True: [{"id": "t1", "campaign_id": "c", "campaign": "Brand", "theirs": theirs, "count": 2, "at": "2027-01-01T10:00:00Z", "text": text, "ref": "", "submission": "", "platform": "", "url": ""}]
live = {"AAAAAAAAAAA": {"title": "First", "day": "2026-12-30", "views": 1200, "likes": 30}, "BBBBBBBBBBB": {"title": "Second", "day": "2026-12-31", "views": 80, "likes": 2}}
sent, says = [], ["sent"]
S.numbers, S.picture, S.chat = lambda ids: {i: live[i] for i in ids if i in live}, lambda page, name, rows: "/x/stats.png", lambda page, x, ts, really: sent.append(x) or says[0]
go = lambda text, **k: S.answer(None, thread(text, **k), posts, {"c": {"brand": "Brand Inc"}})

assert go("Nice clips, thank you!") == [] and go("please send your stats", theirs=False) == [] and not sent                     # no question, or our own last word
out = go("Can you share the stats of your clips?"); m = sent[0]
assert len(sent) == 1 and m["thread"] == "t1" and m["brand"] == "Brand Inc" and m["files"] == ["/x/stats.png"] and "1,200 views" in m["text"] and "First" in m["text"] and "999" not in m["text"] and "70 views" in m["text"] and "computer" not in m["text"] and out == [("Brand", "sent", False)], (out, m)
assert go("Can you share the stats of your clips?") == [] and len(sent) == 1                                                     # answered once
S.BOOK.unlink(); out = go("Please send a screen recording of your audience analytics"); assert out == [("Brand", "sent", True)] and "computer" in sent[-1]["text"] and json.loads(S.BOOK.read_text())["stats:t1:2027-01-01T10:00:00Z"]["audience"] is True      # countries and age: only the Mac can record them, the owner hears of it
assert "recording" not in S.BOOK.read_text()                                                                                       # state/ is public: never the brand's words
S.BOOK.unlink(); says[0] = "no message box"; go("send stats please"); go("send stats please"); n = len(sent); assert go("send stats please") == [] and len(sent) == n      # two tries, then it is the owner's
S.BOOK.unlink(); says[0] = "not sure it went out"; go("send stats please"); n = len(sent); assert go("send stats please") == [] and len(sent) == n                        # in doubt never twice
import brand_chat as B  # noqa: E402
S.BOOK.unlink(); says[0] = "sent"; S.RECORDED = T / "rec.json"; S.RECORDED.write_text(json.dumps({"Brand": {"youtube us": "2027-01-02"}})); q = "Please send a screen recording of your audience analytics in our whop support chat"
ask = lambda: S.answer(None, [{**thread(q)[0], "url": posts[0]["url"]}], posts, {"c": {"brand": "Brand Inc"}})                       # noqa: E731
assert ask() == [("Brand", "sent", False)] and "in your Whop support chat" in sent[-1]["text"] and "2 January" in sent[-1]["text"] and "computer" not in sent[-1]["text"]      # the recording of that page is there already: nobody has to open the Mac
assert json.loads(S.BOOK.read_text())["stats:t1:2027-01-01T10:00:00Z"]["audience"] is True                                          # a fresh one follows when the Mac is open anyway
S.BOOK.unlink(); S.RECORDED.write_text(json.dumps({"Brand": {"instagram us": "2027-01-02"}})); assert ask() == [("Brand", "sent", True)] and "computer" in sent[-1]["text"]      # another page's recording is no answer
B.ROOT = T; (T / "campaigns" / "x").mkdir(parents=True); (T / "campaigns" / "x" / "rules.yaml").write_text("campaign: {name: 'Brand !', stats_chat: brandhouse}"); assert B.whop("brand !") == "brandhouse" and B.whop("Other") == ""      # only an address the owner's own rules name
print("PROVEN")
