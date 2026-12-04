"""Mac availability windows (config/autopilot.yaml: mac_on_ist, browser_jobs_ist). Times are IST; a window may cross midnight."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

IST = timezone(timedelta(hours=5, minutes=30))
CFG = yaml.safe_load((Path(__file__).resolve().parent.parent / "config" / "autopilot.yaml").read_text())


def _span(key: str) -> tuple[int, int]:
    a, b = CFG[key].split("-")
    f = lambda t: int(t[:2]) * 60 + int(t[3:])  # noqa: E731
    return f(a), f(b)


def inside(key: str, now: datetime | None = None) -> bool:
    n = (now or datetime.now(timezone.utc)).astimezone(IST)
    m, (a, b) = n.hour * 60 + n.minute, _span(key)
    return a <= m < b if a < b else (m >= a or m < b)


def silent_hours(last: datetime, now: datetime | None = None, key: str = "mac_on_ist") -> float:
    """Hours of expected-on time that passed with no heartbeat (0 outside the window, overnight/daytime gaps never count)."""
    now = now or datetime.now(timezone.utc)
    if not inside(key, now):
        return 0.0
    a = _span(key)[0]
    start = now.astimezone(IST).replace(hour=a // 60, minute=a % 60, second=0, microsecond=0)
    if start > now.astimezone(IST):
        start -= timedelta(days=1)
    return (now - max(last, start.astimezone(timezone.utc))).total_seconds() / 3600
