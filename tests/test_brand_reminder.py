#!/usr/bin/env python3
"""The two-day reminder: one message per brand, only when the brand is really silent, never twice, never to a campaign the owner ended. Nothing is sent."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import brand_reminder as B  # noqa: E402

NOW = datetime(2026, 12, 31, 12, tzinfo=timezone.utc)
ago = lambda h: (NOW - timedelta(hours=h)).isoformat().replace("+00:00", "Z")
camps = {i: {"name": n, "brand": n + " Inc", "open": True} for i, n in (("c1", "Shoes"), ("c2", "Cards"), ("c3", "Ended"), ("c4", "New"), ("c5", "Adult"))}
camps["c3"]["name"], camps["c5"]["open"] = "Mobile Edtech App | Peptides", False
D = lambda c, h, s="pending": {"id": f"d{c}{h}{s}", "campaignId": c, "status": s, "createdAt": ago(h)}
P = lambda c, h, s="pending", **k: {"id": f"p{c}{h}{s}", "campaignId": c, "status": s, "createdAt": ago(h), "isDeleted": False, **k}
T = lambda c, h, theirs=False: {"id": "t" + c, "campaign_id": c, "campaign": camps[c]["name"], "theirs": theirs, "count": 1, "at": ago(h), "text": "", "submission": "", "ref": ""}
due = lambda drafts=(), posts=(), threads=(), sent=None: B.due(list(drafts), list(posts), list(threads), camps, sent or {}, NOW, skip=("Peptides",))
who = lambda *a, **k: [x["campaign_id"] for x in due(*a, **k)]

assert who([D("c1", 50)]) == ["c1"] and who([D("c1", 40)]) == [], "two full days"
assert who([D("c1", 50, "approved"), D("c1", 60, "rejected")]) == [], "answered"
assert who([], [P("c2", 50), P("c2", 70, isDeleted=True)]) == ["c2"]
x = due([D("c1", 50), D("c1", 90), D("c1", 3)], [P("c1", 60)])
assert len(x) == 1 and "2 drafts" in x[0]["text"] and "1 posted clip" in x[0]["text"] and "28 December" not in x[0]["text"] and "27 December" in x[0]["text"] and x[0]["brand"] == "Shoes Inc", x
assert who([D("c1", 90)], [], [T("c1", 30)]) == [] and who([D("c1", 90)], [], [T("c1", 49)]) == ["c1"], "we wrote less than two days ago"
assert who([D("c1", 90)], [], [T("c1", 60, theirs=True)]) == [], "the brand wrote last: that is ours to answer, not a reminder"
assert who([D("c3", 90), D("c5", 90)]) == [], "ended by the owner, or closed"
assert who([D("c1", 300)], sent={"c1": {"at": ago(72), "n": 1, "how": "sent"}}) == [] and who([D("c1", 300)], sent={"c1": {"at": ago(97), "n": 1, "how": "sent"}}) == ["c1"], "four days after the first one"
assert who([D("c1", 900)], sent={"c1": {"at": ago(500), "n": 3, "how": "sent"}}) == [], "three are enough"
assert who([D("c1", 60)], sent={"c1": {"at": ago(500), "n": 3, "how": "sent"}}) == ["c1"], "new work after the last reminder counts anew"
assert who([D("c1", 90)], sent={"c1": {"at": ago(5), "n": 1, "how": "not sure it went out"}}) == [], "in doubt: not the same message twice"
assert all("@" not in x["text"] and len(x["text"]) < 420 for x in due([D("c1", 90)], [P("c2", 90)]))
# a step on the server that takes too long: the reminder and the alarms after it still run
import oracle_4h8_runner as O  # noqa: E402
r = O.run([sys.executable, "-c", "print('half', flush=True); import time; time.sleep(9)"], timeout=1); assert r.returncode == 124 and "too long" in r.stderr, r

print("PROVEN")
