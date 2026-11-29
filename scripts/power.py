"""Power rule (owner, 2026-11-29): heavy work (clip-making, growth Reels) only when the Mac is charging OR the
battery is above 60%. At 60% or lower on battery it pauses, also between clips, and resumes when plugged in."""
import re
import subprocess

MIN_BATTERY = 60


def status() -> tuple[bool, int]:
    out = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
    pct = int(m.group(1)) if (m := re.search(r"(\d+)%", out)) else 100
    return "AC Power" in out, pct


def ok() -> tuple[bool, str]:
    ac, pct = status()
    if ac:
        return True, f"charging ({pct}%)"
    if pct > MIN_BATTERY:
        return True, f"battery {pct}% (> {MIN_BATTERY}%)"
    return False, f"battery {pct}% <= {MIN_BATTERY}%: clip-making paused until the charger is connected"
