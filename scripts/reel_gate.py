"""Deterministic reel gate (no LLM): cut rhythm (ffmpeg scene score), optical-flow motion energy (cv2 Farneback), hook motion spike (first 1.5 s), dead air (silencedetect).
Thresholds are CALIBRATED on the reference reels (state/gate_thresholds.json = p10/p90 of refs), refs must pass.
  python scripts/reel_gate.py calibrate     measure state/ref_inbox/*.mp4 -> state/gate_refs.json + gate_thresholds.json
  python scripts/reel_gate.py check reel.mp4   prints JSON, exit 1 on fail; logs state/gate.json"""
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
TH = ROOT / "state" / "gate_thresholds.json"


def measure(mp4: str, maxdur: float = 60) -> dict:
    cap = cv2.VideoCapture(mp4); fps = cap.get(cv2.CAP_PROP_FPS) or 30; dur = min(cap.get(cv2.CAP_PROP_FRAME_COUNT) / fps, maxdur)
    e, prev, t = [], None, 0.0
    while t < dur - 0.2:                                                   # 5 samples/s, flow between consecutive samples
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(fr, (108, 192)), cv2.COLOR_BGR2GRAY)
        if prev is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, g, None, .5, 2, 15, 2, 5, 1.1, 0); e.append(float(np.hypot(fl[..., 0], fl[..., 1]).mean()))
        prev = g; t += 0.2
    e = np.array(e) if e else np.zeros(1)
    win = [float(e[i:i + 5].mean()) for i in range(0, max(len(e) - 4, 1), 5)]       # 1 s windows
    w05 = [float(e[i:i + 3].mean()) for i in range(0, max(len(e) - 2, 1), 3)]       # ~0.6 s windows
    med = float(np.median(e)) or 1e-6; events = int(sum(1 for a, b, c in zip(e, e[1:], e[2:]) if b > 1.8 * med and b >= a and b >= c))   # motion peaks (object/caption/camera events)
    r = subprocess.run(["ffmpeg", "-i", mp4, "-t", str(maxdur), "-vf", "select='gt(scene,0.25)',metadata=print", "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    cuts = len(re.findall(r"pts_time", r))
    s = subprocess.run(["ffmpeg", "-i", mp4, "-t", str(maxdur), "-af", "silencedetect=n=-38dB:d=0.25", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    dead = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", s)]
    return {"dur": round(dur, 1), "hard_cuts_per_10s": round(cuts / max(dur, 1) * 10, 1), "motion_mean": round(float(e.mean()), 3), "win05_p10": round(float(np.percentile(w05, 10)), 3), "events_per_s": round(events / max(dur, 1), 2),
            "static_windows": sum(1 for w in win if w < 0.05), "hook_ratio": round(float(e[:7].mean() / max(e.mean(), 1e-6)), 2), "dead_air_max": round(max(dead, default=0), 2)}


def calibrate() -> int:
    ms = {}
    for f in sorted((ROOT / "state" / "ref_inbox").glob("*.mp4")):
        try: ms[f.stem] = measure(str(f))
        except Exception as ex: print(f.stem, ex, file=sys.stderr)
    (ROOT / "state" / "gate_refs.json").write_text(json.dumps(ms, indent=1))
    P = lambda k, q: float(np.percentile([m[k] for m in ms.values()], q))      # noqa: E731
    th = {"motion_mean_min": round(P("motion_mean", 10), 3), "win05_p10_min": round(P("win05_p10", 10), 3), "events_per_s_min": round(P("events_per_s", 10), 2), "static_windows_max": int(P("static_windows", 90)),
          "hook_ratio_min": round(P("hook_ratio", 10), 2), "dead_air_max": round(max(P("dead_air_max", 90), 0.25), 2), "n_refs": len(ms),
          "dist": {k: [round(P(k, q), 3) for q in (10, 50, 90)] for k in ("motion_mean", "win05_p10", "events_per_s", "hook_ratio", "hard_cuts_per_10s", "dead_air_max")}, "note": "p10/p50/p90 over all refs; no hard-cut gate (refs use continuous motion)"}
    TH.write_text(json.dumps(th, indent=1)); print(th)
    return 0


def check(mp4: str) -> int:
    th = json.loads(TH.read_text()); m = measure(mp4); fails = []
    if m["motion_mean"] < th["motion_mean_min"]: fails.append(f"motion energy {m['motion_mean']} < {th['motion_mean_min']}")
    if m["win05_p10"] < th["win05_p10_min"]: fails.append(f"0.6 s motion floor {m['win05_p10']} < {th['win05_p10_min']}")
    if m["events_per_s"] < th["events_per_s_min"]: fails.append(f"change events/s {m['events_per_s']} < {th['events_per_s_min']}")
    if m["static_windows"] > th["static_windows_max"]: fails.append(f"{m['static_windows']} static 1 s windows > {th['static_windows_max']}")
    if m["hook_ratio"] < th["hook_ratio_min"]: fails.append(f"hook motion ratio {m['hook_ratio']} < {th['hook_ratio_min']}")
    if m["dead_air_max"] > th["dead_air_max"]: fails.append(f"dead air {m['dead_air_max']}s > {th['dead_air_max']}s")
    out = {"file": Path(mp4).name, "metrics": m, "fails": fails, "pass": not fails}
    try:
        f = ROOT / "state" / "gate.json"; log = json.loads(f.read_text()) if f.exists() else []
        f.write_text(json.dumps((log + [out])[-100:], indent=1))
    except Exception: pass
    print(json.dumps(out)); return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(calibrate() if sys.argv[1] == "calibrate" else check(sys.argv[2]))
