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


def keep_awake(pid: int):
    """Hold a macOS 'no idle sleep' assertion (caffeinate -i) until process `pid` exits, so the Mac cannot fall asleep
    mid-job (battery profile has sleep=1). Display may still sleep; the assertion dies with the helper run, so the Mac
    sleeps normally between runs. Returns the Popen (or None if caffeinate is missing)."""
    try:
        return subprocess.Popen(["caffeinate", "-i", "-w", str(pid)],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except FileNotFoundError:
        return None
