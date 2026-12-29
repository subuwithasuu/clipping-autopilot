"""Build 50 unique, high-hook 1080x1920 Parrot Finance reels + thumbnails (no Shark Tank/ABC naming)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_studio_batch import render_clip  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_MP4 = ROOT / "work" / "parrot" / "source_syBO69j5SjI.mp4"
TRANSCRIPT = ROOT / "work" / "parrot" / "transcript.json"
OUT_DIR = ROOT / "work" / "parrot" / "finals_50"

TRIGGERS = {
    "million": ("THEY PITCHED A MILLION-DOLLAR INVESTING APP", "MILLION DEAL"),
    "valuation": ("THE VALUATION NUMBER THAT STUNNED THE ROOM", "VALUATION SHOCK"),
    "equity": ("HOW MUCH EQUITY DID THE FOUNDERS GIVE UP?", "EQUITY SPLIT"),
    "user": ("HOW THOUSANDS OF USERS TRACK TOP INVESTORS", "USER GROWTH"),
    "download": ("THE APP THAT TRACKS WHAT TOP TRADERS BUY", "TRACK TRADERS"),
    "offer": ("WAIT FOR THE FINAL OFFER ON THIS PITCH", "FINAL OFFER"),
    "out": ("WHY THIS INVESTOR WALKED OUT OF THE DEAL", "I AM OUT"),
    "revenue": ("THE REAL REVENUE NUMBERS BEHIND THIS APP", "REVENUE REVEAL"),
    "rich": ("INVEST LIKE THE RICH AND FAMOUS IN SECONDS", "INVEST SMART"),
    "app": ("INSIDE THE APP BUILT FOR EVERYDAY INVESTORS", "PARROT APP"),
    "percent": ("THIS PERCENTAGE CHANGED THE ENTIRE NEGOTIATION", "KEY PERCENT"),
}
DEFAULTS = [
    ("THREE FOUNDERS PITCHED THIS INVESTING APP LIVE", "3 FOUNDERS"),
    ("WATCH HOW THIS PITCH TURNED INTO A BIDDING WAR", "BIDDING WAR"),
    ("THE HARDEST QUESTION IN THE ENTIRE PITCH", "TOUGH QUESTION"),
    ("WOULD YOU TAKE THIS DEAL OR WALK AWAY?", "TAKE THE DEAL?"),
    ("HOW PARROT SIMPLIFIES TRACKING TOP PORTFOLIOS", "PORTFOLIO TRACK"),
]


def pick_windows(target: int = 50) -> list[dict]:
    segs = json.loads(TRANSCRIPT.read_text())
    n = len(segs)
    candidates = []
    i = 2  # skip "First in the tank..." intro at 0-16s
    while i < n:
        t0 = float(segs[i][0])
        j = i
        parts = []
        while j < n and float(segs[j][1]) - t0 < 23.0:
            parts.append(str(segs[j][2]).strip())
            j += 1
        dur = float(segs[min(j, n - 1)][1]) - t0
        txt = " ".join(parts)
        low = txt.lower()
        if dur < 16.0 or "shark tank" in low or "abc" in low:
            i += 1
            continue
        score = 1
        hk, th = DEFAULTS[i % len(DEFAULTS)]
        for kw, (h, t) in TRIGGERS.items():
            if kw in low:
                score += 4
                hk, th = h, t
        if any(c.isdigit() for c in low):
            score += 2
        candidates.append({
            "start": t0,
            "dur": min(dur, 26.0),
            "score": score,
            "hook": hk,
            "thumb": th,
        })
        i += 2  # step densely so we can get 50 distinct entry points across the 11-min pitch

    candidates.sort(key=lambda x: (-x["score"], x["start"]))
    picked = []
    for c in candidates:
        if any(abs(p["start"] - c["start"]) < 10.0 for p in picked):
            continue
        picked.append(c)
        if len(picked) >= target:
            break
    picked.sort(key=lambda x: x["start"])
    return picked


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    windows = pick_windows(50)
    manifest = []
    for idx, w in enumerate(windows, 1):
        out_mp4 = OUT_DIR / f"parrot-studio-{idx:02d}.mp4"
        if not out_mp4.exists():
            render_clip(
                campaign="parrot",
                src_video=SRC_MP4,
                start_s=w["start"],
                duration_s=w["dur"],
                hook_text=w["hook"],
                thumb_text=w["thumb"],
                out_mp4=out_mp4,
                transcript_json=TRANSCRIPT,
            )
        manifest.append({
            "id": f"parrot-studio-{idx:02d}",
            "file": str(out_mp4),
            "thumb": str(out_mp4.with_name(f"parrot-studio-{idx:02d}-thumb.jpg")),
            "start": w["start"],
            "dur": w["dur"],
            "hook": w["hook"],
            "caption_ig": f"{w['hook'].title()}. Link in bio to download Parrot! @ParrotFinance #ParrotPartner",
            "caption_yt": f"{w['hook'].title()}. Link in bio to download Parrot! @Parrot_Finance1 #ParrotPartner",
        })
        if idx % 10 == 0:
            print(f"Parrot progress: {idx}/{len(windows)}")
    (OUT_DIR / "parrot_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"PARROT_DONE total={len(manifest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
