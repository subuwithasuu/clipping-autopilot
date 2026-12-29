"""Build 50 unique, high-hook 1080x1920 Boxabl reels + thumbnails using Reel Studio styling."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reel_studio_batch import render_clip  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "campaigns" / "boxabl" / "source"
OUT_DIR = ROOT / "work" / "boxabl" / "finals"
POSTED_CSV = ROOT / "campaigns" / "boxabl" / "posted.csv"

VIDEOS = ["0Cdqs2Q1Vis", "8JMrfSFQdpo", "eS-fnedN2yI", "uu5aORByttg"]

BANNED_WORDS = {"kanye", "stock", "ticker", "nasdaq", "ipo", "sec", "scam", "lawsuit"}
HOOK_TRIGGERS = {
    "elon": ("ELON MUSK'S $50,000 FOLDABLE HOUSE", "ELON'S $50K HOUSE"),
    "musk": ("WHY ELON MUSK PICKED THIS TINY HOME", "MUSK'S TINY HOME"),
    "car": ("THEY DROPPED A CAR ON THIS HOUSE", "CAR VS HOUSE"),
    "90 minutes": ("ONE HOUSE BUILT EVERY 90 MINUTES", "90 MIN HOUSE"),
    "15 minutes": ("A FULL HOUSE UNFOLDED IN 15 MINUTES", "15 MIN UNFOLD"),
    "wait": ("THE 160,000-PERSON BOXABL WAITLIST", "160K WAITLIST"),
    "160": ("160,000 PEOPLE ARE WAITING FOR THIS", "160K WAITING"),
    "50,000": ("HOW THIS $50,000 HOUSE FOLDS OPEN", "$50K FOLD HOUSE"),
    "60,000": ("INSIDE A $60,000 BOXABL CASITA", "$60K CASITA"),
    "factory": ("INSIDE THE MASSIVE BOXABL MEGA-FACTORY", "MEGA FACTORY"),
    "hurricane": ("CAN THIS FOLDABLE HOUSE SURVIVE A HURRICANE?", "HURRICANE TEST"),
    "shower": ("THE FULL-SIZE BATHROOM INSIDE A FOLDABLE BOX", "FULL BATHROOM"),
    "kitchen": ("FULL KITCHEN HIDDEN INSIDE A TINY BOX", "FULL KITCHEN"),
    "truck": ("HOW THEY SHIP AN ENTIRE HOUSE ON ONE TRUCK", "HOUSE ON TRUCK"),
    "fold": ("WATCH THIS ENTIRE HOUSE FOLD IN SECONDS", "WATCH IT FOLD"),
}
DEFAULT_HOOKS = [
    ("HOW BOXABL IS ENDING TRADITIONAL MORTGAGES", "END MORTGAGES"),
    ("THIS FOLDABLE HOUSE CHANGES EVERYTHING", "GAME CHANGER"),
    ("INSIDE THE VIRAL BOXABL CASITA TOUR", "CASITA TOUR"),
    ("WHY EVERYONE IS TALKING ABOUT BOXABL", "BOXABL VIRAL"),
    ("BUILT LIKE A CAR, LIVED IN LIKE A HOME", "BUILT LIKE A CAR"),
]


def load_posted_ranges() -> list[tuple[str, float]]:
    out = []
    if POSTED_CSV.exists():
        for row in csv.DictReader(open(POSTED_CSV, encoding="utf-8")):
            if row.get("source_video") and row.get("start_s"):
                try:
                    out.append((row["source_video"], float(row["start_s"])))
                except ValueError:
                    pass
    return out


def pick_windows(target: int = 50) -> list[dict]:
    posted = load_posted_ranges()
    candidates = []
    for vid in VIDEOS:
        tpath = ROOT / "work" / f"{vid}.transcript.json"
        if not tpath.exists() or not (SRC_DIR / f"{vid}.mp4").exists():
            continue
        segs = json.loads(tpath.read_text()).get("segments", [])
        n = len(segs)
        i = 0
        while i < n:
            t0 = float(segs[i]["start"])
            # skip if near already-posted timestamp
            if any(pv == vid and abs(ps - t0) < 22.0 for pv, ps in posted):
                i += 1
                continue
            j = i
            text_parts = []
            while j < n and float(segs[j]["end"]) - t0 < 23.0:
                text_parts.append(segs[j]["text"].strip())
                j += 1
            dur = float(segs[min(j, n - 1)]["end"]) - t0
            full_txt = " ".join(text_parts).lower()
            if dur < 16.0 or any(b in full_txt for b in BANNED_WORDS):
                i += 1
                continue
            score = 1
            hook_text, thumb_text = DEFAULT_HOOKS[(i + len(vid)) % len(DEFAULT_HOOKS)]
            for kw, (hk, th) in HOOK_TRIGGERS.items():
                if kw in full_txt:
                    score += 5
                    hook_text, thumb_text = hk, th
            if any(c.isdigit() for c in full_txt):
                score += 2
            candidates.append({
                "vid": vid,
                "start": t0,
                "dur": min(dur, 26.0),
                "score": score,
                "hook": hook_text,
                "thumb": thumb_text,
                "snippet": " ".join(text_parts)[:140],
            })
            i = max(j, i + 3)

    candidates.sort(key=lambda x: (-x["score"], x["vid"], x["start"]))
    picked = []
    for c in candidates:
        if any(p["vid"] == c["vid"] and abs(p["start"] - c["start"]) < 12.0 for p in picked):
            continue
        picked.append(c)
        if len(picked) >= target:
            break
    return picked


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    windows = pick_windows(100)
    manifest = []
    for idx, w in enumerate(windows, 1):
        out_mp4 = OUT_DIR / f"boxabl-studio-{idx:02d}.mp4"
        if not out_mp4.exists():
            render_clip(
                campaign="boxabl",
                src_video=SRC_DIR / f"{w['vid']}.mp4",
                start_s=w["start"],
                duration_s=w["dur"],
                hook_text=w["hook"],
                thumb_text=w["thumb"],
                out_mp4=out_mp4,
                transcript_json=ROOT / "work" / f"{w['vid']}.transcript.json",
            )
        manifest.append({
            "id": f"boxabl-studio-{idx:02d}",
            "file": str(out_mp4),
            "thumb": str(out_mp4.with_name(f"boxabl-studio-{idx:02d}-thumb.jpg")),
            "source": w["vid"],
            "start": w["start"],
            "dur": w["dur"],
            "hook": w["hook"],
            "caption": f"{w['hook'].title()} — inside the foldable BOXABL Casita. @BOXABL #boxabl #tinyhome #elonmusk #housing",
        })
        if idx % 10 == 0:
            print(f"Boxabl progress: {idx}/{len(windows)}")
    (OUT_DIR / "boxabl_manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"BOXABL_DONE total={len(manifest)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
