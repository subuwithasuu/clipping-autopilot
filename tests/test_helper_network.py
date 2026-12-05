"""Simulated network drop: network() must wait with backoff and resume the SAME run when it returns (inside the window),
and give up at once outside the window. Run: .venv/bin/python tests/test_helper_network.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import mac_helper as h, window  # noqa: E402

calls, sleeps = {"n": 0}, []
h.time.sleep = lambda s: sleeps.append(s)


def flaky(*a, **k):
    calls["n"] += 1
    if calls["n"] <= 4:
        raise OSError("offline")


h.urllib.request.urlopen = flaky
window.inside = lambda key, now=None: True
assert h.network() is True and sleeps == [30, 60, 120, 240], sleeps          # 4 failures, backoff doubles, then resumes
calls["n"], sleeps[:] = 0, []
window.inside = lambda key, now=None: False
assert h.network() is False and sleeps == []                                 # outside the window: no waiting
print("PROVEN: backoff 30/60/120/240 s then resume; gives up immediately outside the window")
print("gap check:", h.log_gap())
