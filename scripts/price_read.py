#!/usr/bin/env python3
"""Reads auction clips: card, the app's price, every bid and the hammer, out of their pictures. Apple's own text reader: only on the Mac, free, no network, no model. Needs Xcode's command line tools (swiftc) once.
  python scripts/price_read.py pokemon-clipping fresh3/1 fresh3/2:0-10 ...     -> lines in campaigns/<c>/prices.yaml (:0-10 = only these seconds, for a clip with two cards)
Then look at every clip once: a Japanese card name has to be written by hand (it stays when the clip is read again), and a clip whose app price changes on the way is no good for a comparison (the command says so)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MONEY = re.compile(r"(?:US)?\$\s?([\d,]+(?:\.\d\d)?)")
SWIFT = r"""import AVFoundation
import Vision
let a = CommandLine.arguments, gen = AVAssetImageGenerator(asset: AVURLAsset(url: URL(fileURLWithPath: a[1])))
gen.appliesPreferredTrackTransform = true; gen.requestedTimeToleranceBefore = .zero; gen.requestedTimeToleranceAfter = CMTime(value: 1, timescale: 30)
var t = Double(a[2])!
while t < Double(a[3])! {
  autoreleasepool {
    if let img = try? gen.copyCGImage(at: CMTime(seconds: t, preferredTimescale: 600), actualTime: nil) {
      let r = VNRecognizeTextRequest(); r.recognitionLevel = .accurate; r.usesLanguageCorrection = false; r.minimumTextHeight = 0.008
      try? VNImageRequestHandler(cgImage: img, options: [:]).perform([r])
      let rows: [[String: Any]] = (r.results ?? []).compactMap { o in guard let c = o.topCandidates(1).first else { return nil }; return ["s": c.string, "x": o.boundingBox.minX, "y": 1 - o.boundingBox.maxY] }
      if let d = try? JSONSerialization.data(withJSONObject: ["t": t, "r": rows]) { print(String(data: d, encoding: .utf8)!) }
    }
  }
  t += 0.25
}
"""


def auction(rows: list[dict]) -> dict:
    """The last auction that ends in the clip. Bids are whole dollars and only climb: a number that falls and stays down is the next card, one that is gone in the next picture was misread."""
    seen, sold, window, ticks = [], [], [], []
    for d in rows:
        own = next((x for x in d["r"] if "WHATPRICE" in x["s"].upper().replace(" ", "")), None); prices = [(x["x"], x["y"], float(m[1].replace(",", ""))) for x in d["r"] if (m := MONEY.fullmatch(x["s"].strip()))]
        if own:
            p = min((q for q in prices if q[0] < .35 and -.005 < q[1] - own["y"] < .09), default=None); name = next((x["s"] for x in d["r"] if ":" in x["s"] and abs(x["x"] - own["x"]) < .04 and .035 < own["y"] - x["y"] < .085), None)
            window.append((d["t"], p and p[2], name and re.sub(r":.*", "", name)))
        bid = [q[2] for q in prices if q[0] > .7 and q[1] > .68 and q[2] == int(q[2])]
        if bid:
            seen.append((d["t"], int(bid[-1])))
        left = next((int(m[1]) * 60 + int(m[2]) for x in d["r"] if x["x"] > .5 and x["y"] > .7 and (m := re.search(r"\b(\d\d):(\d\d)$", x["s"]))), None)
        if left is not None and left < 600 and (not ticks or ticks[-1][1] != left):
            ticks.append([d["t"], left])
        if any(x["s"].strip().lower() == "sold" for x in d["r"]):
            sold.append(d["t"])
    runs = [[]]
    for i, (t, p) in enumerate(seen):
        near = [q for _, q in seen[i:i + 4]]; top = runs[-1][-1][1] if runs[-1] else 0
        if near.count(p) < 2 and i + 1 < len(seen):
            continue
        if p > top:
            runs[-1].append([t, p])
        elif p < top and max(near) < top:
            runs.append([[t, p]])
    for k in range(len(runs) - 1, -1, -1):
        over = runs[k + 1][0][0] if k + 1 < len(runs) else 1e9; end = next((t for t in sold if runs[k] and runs[k][-1][0] <= t < over), None)
        if end is not None:
            w = [x for x in window if runs[k][0][0] <= x[0] <= end + 1]; last = lambda i: Counter(x[i] for x in w[-16:] if x[i]).most_common(1)
            app = Counter(x[1] for x in w if x[1]); return {"card": last(2)[0][0] if last(2) else "?", "app": last(1)[0][0] if last(1) else None, "sold": end, "bids": runs[k]} | ({"clock": c} if 1 < len(c := [x for x in ticks if runs[k][0][0] <= x[0] < end]) < 20 else {}) | ({"app_changed": [p for p, n in app.most_common() if n > 3]} if sum(n > 3 for n in app.values()) > 1 else {})
    return {}


def read(tool: Path, film: Path, a: float, b: float) -> list[dict]:
    return [json.loads(x) for x in subprocess.run([tool, film, str(a), str(b)], capture_output=True, text=True, check=True).stdout.splitlines()]


def main() -> int:
    c, clips = sys.argv[1], sys.argv[2:]; home = ROOT / "campaigns" / c; f = home / "prices.yaml"; known = (yaml.safe_load(f.read_text()) or {}) if f.exists() else {}
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as pool:
        (Path(tmp) / "r.swift").write_text(SWIFT); tool = Path(tmp) / "r"; subprocess.run(["swiftc", "-O", tmp + "/r.swift", "-o", tool], check=True, capture_output=True); jobs = {}
        for clip in clips:
            src, _, part = clip.partition(":"); film = home / "source" / f"{src}.mp4"; a, b = map(float, part.split("-")) if part else (0, float(subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration", "-of", "csv=p=0", film], capture_output=True, text=True).stdout))
            jobs[src] = [pool.submit(read, tool, film, x, min(b, x + 15)) for x in [a + 15 * k for k in range(int((b - a - .01) // 15) + 1)]]
        for src, parts in jobs.items():
            r = auction([d for p in parts for d in p.result()])
            if not r:
                print(f"{src}: no hammer in this clip, left out"); continue
            r["card"] = known.get(src, r)["card"]; known[src] = r; print(f"{src}: {r['card']}, app {r['app']}, {r['bids'][0][1]} to {r['bids'][-1][1]} in {len(r['bids'])} bids, sold at {r['sold']}" + (f"  LOOK: the app's price changes: {r['app_changed']}" if "app_changed" in r else ""))
    head = "# Read by scripts/price_read.py out of the brand's clips. card, app = the app's price, sold = second of the hammer, bids = [second, dollars], clock = [second, seconds left] of short auctions. One clip per line.\n"
    f.write_text(head + "".join(f"{k}: {json.dumps(v, ensure_ascii=False)}\n" for k, v in sorted(known.items(), key=lambda x: [int(n) for n in re.findall(r"\d+", x[0])]))); return 0


if __name__ == "__main__":
    sys.exit(main())
