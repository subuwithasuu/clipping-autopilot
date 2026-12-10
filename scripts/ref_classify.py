"""Classify downloaded reference reels (Mac, local files only) as speaker-led / mixed / faceless-graphic by YuNet face detection (1 fps) + cut rhythm (ffmpeg scene score).
Writes state/ref_classes.json (numbers only, no video). python scripts/ref_classify.py"""
import json
import re
import subprocess
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent.parent
MODEL = str(Path.home() / "tools" / "yunet" / "yunet.onnx")      # opencv_zoo YuNet (MIT, 230 KB); Haar cascades are missing from this cv2 build


def one(mp4: Path) -> dict:
    cap = cv2.VideoCapture(str(mp4)); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = cap.get(cv2.CAP_PROP_FRAME_COUNT); dur = n / fps
    faces, area, tot, seq = 0, [], 0, []
    t = 0.5
    while t < min(dur, 75):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
        if not ok: break
        g = cv2.resize(fr, (270, int(270 * fr.shape[0] / fr.shape[1])))
        det = cv2.FaceDetectorYN.create(MODEL, "", (g.shape[1], g.shape[0]), 0.8)
        _, res = det.detect(g)
        f = [] if res is None else [(0, 0, float(r[2]), float(r[3])) for r in res if r[3] > g.shape[0] * 0.07]
        has = len(f) > 0; tot += 1; faces += has; seq.append(int(has))
        if has: area.append(max(w * h for (_, _, w, h) in f) / (g.shape[0] * g.shape[1]))
        t += 1.0
    r = subprocess.run(["ffmpeg", "-i", str(mp4), "-t", "75", "-vf", "select='gt(scene,0.3)',metadata=print", "-an", "-f", "null", "-"], capture_output=True, text=True)
    cuts = len(re.findall(r"pts_time", r.stderr)); span = min(dur, 75)
    share = faces / max(tot, 1)
    alt = sum(1 for a, b in zip(seq, seq[1:]) if a != b)
    return {"dur": round(span, 1), "face_share": round(share, 2), "face_area": round(sum(area) / len(area), 3) if area else 0, "cuts_per_10s": round(cuts / span * 10, 1), "face_graphic_switches": alt,
            "class": "speaker-led" if share >= 0.45 else "mixed (face+graphic)" if share >= 0.12 else "faceless/graphic"}


def main() -> int:
    out = {}
    for f in sorted((ROOT / "state" / "ref_inbox").glob("*.mp4")):
        try: out[f.stem] = one(f)
        except Exception as e: out[f.stem] = {"error": str(e)[:80]}; print(f.stem, e, file=sys.stderr)
    (ROOT / "state" / "ref_classes.json").write_text(json.dumps(out, indent=1))
    from collections import Counter
    c = Counter(v.get("class") for v in out.values()); print(dict(c))
    for k in ("speaker-led", "mixed (face+graphic)", "faceless/graphic"):
        v = [x for x in out.values() if x.get("class") == k]
        if v: print(k, len(v), "cuts/10s", round(sum(x["cuts_per_10s"] for x in v) / len(v), 1), "face_share", round(sum(x["face_share"] for x in v) / len(v), 2), "switches", round(sum(x["face_graphic_switches"] for x in v) / len(v), 1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
