#!/usr/bin/env python3
"""The daily study counts right: bunches, twins, sleeping pages, dead first audience; fresh posts are not judged; a page that cannot be read is named, not guessed."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "scripts"), str(R / "pipeline")]
import account_study as A  # noqa: E402

now = datetime(2026, 12, 31, 12, tzinfo=timezone.utc)
post = lambda h, v, t="t", s=30: {"url": "u", "title": t, "views": v, "likes": 1, "comments": 0, "secs": s, "at": (now - timedelta(hours=h)).strftime("%Y-%m-%dT%H:%M:%SZ")}
f = lambda posts, sis=(), win=None: A.facts("p", {"followers": 3, "posts": posts}, list(sis), win or {"secs": 30}, now)
has = lambda x, w: any(w in y for y in x["findings"])
x = f([post(100 + i, 20, f"different words {i * 7919}") for i in range(6)])
assert x["middle_views"] == 20 and has(x, "6 of 6 posts stay under 200") and has(x, "5 posts came less than 3 hours") and has(x, "no new post for 4 days"), x
assert "sleeps" in f([post(24 * 40, 9)])["findings"][0] and "older than a day" in f([post(3, 0)])["findings"][0]
k = f([post(216, 1300, "a"), post(192, 900, "b"), post(30, 0, "c"), post(20, 4, "d"), post(13, 0, "e"), post(2, 0, "f")]); assert k["stuck"] == 3 and "shown to nobody" in k["findings"][0], k      # 2 Jan 2027: the middle still said 782 views while the last three had none
assert not f([post(30, 0), post(20, 700), post(13, 0)]).get("stuck") and not f([post(13, 0), post(14, 0)]).get("stuck") and f([post(22, 0), post(17, 1), post(13, 0)])["stuck"] == 3      # one that runs, or only two: not stuck. A new channel counts too
assert "Shown to nobody at the moment**: p" in A.report({"day": "d", "campaigns": {"c": {"winners": {}, "pages": [k], "unread": []}}})
y = f([post(30 + 24 * i, 900, w) for i, w in enumerate(["I bought a house", "Dogs in space", "Why he left"])], ["I bought a house!", "Dogs in space", "Why he left"], {"secs": 12})
assert has(y, "3 posts look like another post of ours") and has(y, "30 seconds long, the winners 12") and not has(y, "under 200"), y
z = {"day": "d", "campaigns": {"c": {"winners": {"middle_views": 50000, "secs": 20}, "pages": [y | {"before": 800, "why": "w", "change": "c"}], "unread": ["q (Instagram)"]}}}
t = A.report(z)
assert "winners get 50,000 views" in t and "middle 900 views (+100 since last time)" in t and "- Change: c" in t and "q (Instagram)" in t, t
w = " ".join(A.waiting([{"status": "asked"}, {"youtube": "ready"}], {"brands": {"a": {"campaign": "Boxabl", "how": "this brand takes no messages on Content Rewards"}, "b": {"campaign": "Parrot", "how": "sent"}}}))
assert "1 reels wait" in w and "1 reels are ready" in w and "Boxabl" in w and "Parrot" not in w and "Nothing is ready" in " ".join(A.waiting([], {})), w
now = datetime.now(timezone.utc); z = lambda m: (now - timedelta(minutes=m)).isoformat()
w = " ".join(A.waiting([], {}, [{"id": "fast", "status": "done", "posted_at": z(60), "handed_in_at": z(58)}, {"id": "slow", "status": "done", "posted_at": z(60), "handed_in_at": z(49)}, {"id": "gone", "status": "expired", "posted_at": z(500)}, {"id": "old", "status": "expired", "posted_at": z(30000)}]))
assert "handed in: 2, the slowest 11 minutes" in w and "gone" in w and "old" not in w, w
w = " ".join(A.waiting([], {}, [], set(), [{"campaign": "parrot-finance", "platform": "youtube"}] * 3 + [{"campaign": "boxabl", "platform": "instagram"}])); assert "3 parrot-finance on youtube" in w and "1 boxabl on instagram" in w, w      # posted, but nobody ever handed the link in
w = " ".join(A.waiting([{"youtube": "ready", "channels": ["poke"]}, {"youtube": "ready", "channels": ["ok"]}], {}, [], {"poke"}))
assert "1 approved reels wait for your sign-in** on poke" in w and "- 1 reels are ready" in w, w
# a channel that runs dry is named two days before, with what helps: new reels, or only the brand's answer. What the cloud makes by itself, weak channels and channels without a key are no news
tube = {"poke": {"campaigns": ["pokemon"]}, "fin1": {"campaigns": ["parrot-finance"]}, "fin2": {"campaigns": ["parrot-finance"]}, "box": {"campaigns": ["boxabl"]}, "old": {"campaigns": ["pokemon"], "weak": True}, "shut": {"campaigns": ["harley"]}}
ready = lambda n: [{"youtube": "ready", "campaign": "pokemon"}] * (n - 1) + [{"youtube": "ready", "campaign": "pokemon", "channels": ["poke"]}, {"youtube": "ready", "campaign": "boxabl"}]      # since 1 Jan 2027 a reel belongs to its campaign, seldom to one channel
w = A.stock(ready(4), tube, [{"campaign": "parrot-finance", "status": "draft_pending"}] * 31 + [{"campaign": "parrot-finance", "status": "resolved"}], {"boxabl"}, {"shut"}, {"parrot-finance"})
assert len(w) == 2 and "pokemon" in w[0] and "4 reels" in w[0] and "1 day" in w[0] and "parrot-finance" in w[1] and "31" in w[1] and "2 channels" in w[1], w
one = {"poke": tube["poke"]}; assert len(A.stock(ready(6), one, [], set(), set(), set())) == 1 and not A.stock(ready(7), one, [], set(), set(), set())
n_ = A.notices({"harley": {"text": "No rivals from now on", "first": "2027-01-02T10:00+00:00"}, "old": {"text": "x", "first": "2026-12-20T10:00+00:00"}}, A.datetime.fromisoformat("2027-01-03T12:00+00:00"))      # a brand's new notice is read to the owner for two days
assert len(n_) == 1 and "harley" in n_[0] and "No rivals from now on" in n_[0], n_
print("PROVEN")
