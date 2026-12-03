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


# shortcut: lid closed or a reboot waiting for login still stops runs; upgrade = owner runs `sudo pmset -b sleep 0` if needed.
BRIDGE = ["caffeinate", "-i", "-t", "3900"]   # 65 min: until the next hourly run renews it


def bridge_to_next_run() -> str:
    """Battery profile has sleep=1, and launchd can't start the hourly run while the Mac sleeps. So while the power
    rule allows work (charging or > 60%), keep the Mac awake (no idle sleep; screen may go dark) until the next run.
    At 60% or below on battery it is not renewed, so the Mac sleeps within 65 min. Lid closed still sleeps."""
    subprocess.run(["pkill", "-f", " ".join(BRIDGE)], capture_output=True)
    good, why = ok()
    if not good:
        return f"no bridge ({why}): Mac may sleep until charger"
    subprocess.Popen(BRIDGE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return f"awake until next run ({why})"
