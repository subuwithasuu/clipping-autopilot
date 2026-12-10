"""Same-script A/B in the cloud: ONE fixed script (state/ab_script.json) -> same voice/timeline -> edit plan + render twice, playbook OFF (PLAYBOOK_OFF=1) vs ON,
both with CLIP_STYLE=none; free-VLM score both (pipeline/anim_score.py); append to state/playbook_backtest.json + job summary. No Claude.
  python scripts/playbook_ab.py"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "pipeline"))


def main() -> int:
    import yaml
    from google import genai
    import growth_reel as gr
    import hf_clip, plan_edit, anim_score
    cfg = yaml.safe_load((ROOT / "config" / "growth.yaml").read_text())
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    idx = int(os.environ.get("AB_INDEX") or 0)
    sc = json.loads((ROOT / "state" / "ab_scripts.json").read_text())[idx]
    work = ROOT / "work" / "ab"; work.mkdir(parents=True, exist_ok=True)
    wav = work / "voice.wav"; gr.voice(sc["lines"], wav, cfg); words = gr.words_of(wav); dur = words[-1]["e"] + 0.6
    key = {i for i, w in enumerate(words) if re.search(r"\d|%|\$", w["w"])}
    timeline = [{**w, "key": w["i"] in key, "tag": "main"} for w in words]
    chunks, cur = [], []
    for tw in timeline:
        cur.append(tw)
        if len(cur) >= 3 or re.search(r"[.,?!]$", tw["w"]):
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)
    for k, c in enumerate(chunks):
        nxt = chunks[k + 1][0]["s"] if k + 1 < len(chunks) else c[-1]["e"] + 0.4
        for x in c:
            x["chunk_end"] = min(nxt, c[-1]["e"] + 0.6)
    rules = {"format": {"allowed_layouts": ["kinetic_text", "graphic_full"], "face_min_share": 0, "faceless": True, "notes": "Faceless original Reel: alternate kinetic_text and graphic_full."}}
    os.environ["CLIP_STYLE"] = "none"
    res = {}
    for arm in ("off", "on"):
        if arm == "off":
            os.environ["PLAYBOOK_OFF"] = "1"
        else:
            os.environ.pop("PLAYBOOK_OFF", None)
        ed = plan_edit.plan({"hook_text": sc["hook_text"], "words": words}, timeline, dur, rules, client)
        out = str(work / f"ab_{arm}.mp4")
        hf_clip.render_clip(str(wav), timeline, chunks, dur, ed["segments"], out, keep_project=str(work / f"proj_{arm}"), hook_text=sc["hook_text"])
        s = anim_score.score(out, "", f"ab_{arm}")
        res[arm] = {"total": s["total"], "motion": s["motion"], "legibility": s["legibility"], "composition": s["composition"], "polish": s["polish"],
                    "layouts": [x["layout"] for x in ed["segments"]], "fix": s["fix"]}
    line = f"same-script A/B script {idx}: playbook OFF {res['off']['total']}/10 vs ON {res['on']['total']}/10 (layouts off {res['off']['layouts']} / on {res['on']['layouts']})"
    f = ROOT / "state" / "playbook_backtest.json"
    hist = json.loads(f.read_text()) if f.exists() else []
    f.write_text(json.dumps((hist + [{"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "script": idx, "same_script_ab": res}])[-30:], indent=1))
    rows = ROOT / "state" / "ab_rows"; rows.mkdir(exist_ok=True)       # one file per run: parallel runs no longer overwrite each other's rows (-X theirs lost 2 of 5)
    (rows / f"{datetime.now(timezone.utc):%Y%m%d-%H%M%S}-{idx}.json").write_text(json.dumps({"script": idx, "res": res}))
    print(line)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(line + "\n\n" + json.dumps(res, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
