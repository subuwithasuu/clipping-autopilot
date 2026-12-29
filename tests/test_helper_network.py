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

# just after a start the Mac's sleep log can take minutes (2026-12-27): a line for the diary must not cost the whole run
import json, subprocess, tempfile  # noqa: E401, E402


def slow(args, **_k):
    raise subprocess.TimeoutExpired(args, 60)


h.ROOT, h.sh = Path(tempfile.mkdtemp()), slow
(h.ROOT / "state").mkdir(); (h.ROOT / "state" / "mac_heartbeat.json").write_text(json.dumps({"at": "2026-12-26T00:00+00:00"}))
assert " h since last heartbeat" in h.log_gap()
print("PROVEN: a slow sleep log does not stop the run")
