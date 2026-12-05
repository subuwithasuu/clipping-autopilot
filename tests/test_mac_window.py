"""Outside mac_on_ist the helper starts nothing (no lock, no caffeinate, no jobs). Run: .venv/bin/python tests/test_mac_window.py"""
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import window  # noqa: E402

assert not window.inside("mac_on_ist", datetime(2026, 12, 5, 6, 0, tzinfo=timezone.utc)), "11:30 IST must be outside"   # 11:30 IST
assert window.inside("mac_on_ist", datetime(2026, 12, 5, 13, 0, tzinfo=timezone.utc)), "18:30 IST must be inside"
window.inside = lambda key, now=None: False        # pretend: outside the window
import mac_helper  # noqa: E402
calls = []
mac_helper.subprocess.run = lambda *a, **k: calls.append(a[0]) or type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()
sys.argv = ["mac_helper.py"]
assert mac_helper.main() == 0
assert calls == [["pkill", "-f", "caffeinate -i -t"]], calls     # only drops a leftover keep-awake; no job started
print("PROVEN: outside-window tick skipped, nothing started")
