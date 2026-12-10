"""Animation quality score from the free vision model: 8 frames of a rendered reel vs the closest outlier recipe -> motion/legibility/composition/polish 1-10 + reasons.
Logged to state/anim_scores.json (trend: `python pipeline/anim_score.py trend`) and brain.json. Raises RuntimeError when vision is unavailable (callers: treat as unscored).
  python pipeline/anim_score.py score clip.mp4 [style_id]"""
import json
import statistics
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline")); sys.path.insert(0, str(ROOT / "scripts"))
LOG = ROOT / "state" / "anim_scores.json"
import os
THRESHOLD = float(os.environ.get("ANIM_THRESHOLD") or 6.0)       # test runs set 10 to force the re-render comparison


def reference(style_id: str = "") -> dict:
    import styles
    r = styles.recipes()
    refs = [v for k, v in r.items() if k.startswith("ref-")]
    rec = r.get(style_id) if style_id.startswith("ref-") else (refs[-1] if refs else {})
    return rec or {}


def score(mp4: str, style_id: str = "", clip_id: str = "") -> dict:
    from vlm import ask_vision_json
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout or 20)
    with tempfile.TemporaryDirectory() as d:
        fr = []
        for i in range(8):
            p = Path(d) / f"f{i}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{dur * (i + 0.5) / 8:.2f}", "-i", mp4, "-frames:v", "1", "-vf", "scale=360:-1", str(p)])
            if p.exists():
                fr.append(p)
        ref = reference(style_id)
        try:
            rules = json.dumps(json.loads((ROOT / "state" / "outlier_playbook.json").read_text()).get("rules", []))[:1500]
        except Exception:  # noqa: BLE001
            rules = "none yet"
        brief = json.dumps({k: ref.get(k) for k in ("name", "pace", "animation", "graphics", "caption_style", "signature", "script_structure")})[:1200]
        j = ask_vision_json(f"""You judge the ANIMATION quality of a short vertical reel from 8 frames in time order. The reel is either faceless (graphics and kinetic text only) or SPEAKER-LED/mixed (a real person on screen part of the time, with captions and explainer graphics). For speaker-led/mixed reels judge the graphics, captions, layout changes and how well graphics support the speaker (face not covered, graphics tied to the spoken words); never penalise the presence of a real face or a normal video background. Benchmark = a proven outlier reel's recipe: {brief}\nPlaybook rules from viral outliers (judge how well the reel follows them): {rules}
Score each 1-10 (10 = as good as the best viral animated reels; be strict, 5 = amateur slideshow): motion (variety and richness of movement across frames, not static cards),
legibility (text size, contrast, safe area), composition (balance, depth, focal point, not empty), polish (consistent style, no glitches, professional finish).
JSON: {{"motion":n,"legibility":n,"composition":n,"polish":n,"reasons":{{"motion":"..","legibility":"..","composition":"..","polish":".."}},"fix":"one concrete change to raise the weakest score"}}""", fr, max_tokens=700)
    s = {k: float(j[k]) for k in ("motion", "legibility", "composition", "polish")}
    out = {"id": clip_id or Path(mp4).stem, "style": style_id or "none", "at": datetime.now(timezone.utc).isoformat(timespec="minutes"), **s,
           "total": round(sum(s.values()) / 4, 2), "reasons": j.get("reasons", {}), "fix": j.get("fix", ""), "ref": ref.get("id", "")}
    log = json.loads(LOG.read_text()) if LOG.exists() else []
    LOG.write_text(json.dumps((log + [out])[-300:], indent=1))
    try:
        import brain
        brain.log("score", f"{out['id']} animation score {out['total']}/10 (weakest: {min(s, key=s.get)})", "animation: fix " + out["fix"][:120], to="produce")
    except Exception:  # noqa: BLE001
        pass
    return out


def trend() -> str:
    log = json.loads(LOG.read_text()) if LOG.exists() else []
    by = {}
    for x in log:
        by.setdefault(x["at"][:10], []).append(x["total"])
    return "\n".join(f"{d}: mean {statistics.mean(v):.2f} over {len(v)} reel(s)" for d, v in sorted(by.items())) or "no scores yet"


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["score"]:
        print(json.dumps(score(a[1], a[2] if len(a) > 2 else ""), indent=1))
    elif a[:1] == ["trend"]:
        print(trend())
    else:
        sys.exit(__doc__)
