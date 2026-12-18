"""Growth Reels: original, faceless, motion-graphic Reels that grow our own page (no campaign footage).

Why: country-paid campaigns pay Instagram by the account's follower country, and accounts under 100 followers
earn the lowest rate. Original daily Reels in our niche are the fastest legitimate way to real US followers.

Steps (all automatic; posting only when config/growth.yaml enabled: true):
  1. Topic: an evergreen niche topic, angled on a rising topic (state/topics.json) when it fits.
  2. Script (Gemini): 18-35 s, one idea, a frame-0 hook, a precise open loop, a payoff, a loop-back last line,
     ONLY well-established facts with a named source. A second Gemini pass fact-checks and rejects weak claims.
  3. Voice: Kokoro (local, free), then faster-whisper gives word timings.
  4. Edit plan: plan_edit.py with faceless layouts (kinetic_text + graphic_full), research digest, trends.
  5. Render with hf_clip.py (or --build-only to just build and lint the HyperFrames project), frame QC.
  6. Queue: state/growth_queue.json (+ release 'growth' for GitHub posting).

  python scripts/growth_reel.py --build-only      # system check: script + voice + plan + project, no video
  python scripts/growth_reel.py                   # full: render + QC + queue
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import subprocess
import time
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
OUT = ROOT / "work" / "growth"
QUEUE = ROOT / "state" / "growth_queue.json"

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")
except ImportError:
    pass

SCRIPT_SCHEMA = {"type": "OBJECT", "properties": {
    "topic": {"type": "STRING"}, "hook_text": {"type": "STRING"},
    "lines": {"type": "ARRAY", "items": {"type": "STRING"}},
    "facts": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "claim": {"type": "STRING"}, "source": {"type": "STRING"}}, "required": ["claim", "source"]}},
    "caption": {"type": "STRING"}, "hashtags": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["topic", "hook_text", "lines", "facts", "caption", "hashtags"]}
CHECK_SCHEMA = {"type": "OBJECT", "properties": {
    "ok": {"type": "BOOLEAN"}, "problems": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["ok", "problems"]}


def recent_topics(n=30) -> list[str]:
    q = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
    return [x["topic"] for x in q[-n:]]


ANGLES = ["a counter-intuitive myth-bust", "a one-person story with a dollar figure", "a surprising number the viewer can picture", "a before/after contrast", "a mistake that costs money", "a rule of three with a twist", "a named study or company case"]


def write_script(client, cfg: dict, avoid: str = "", angle: str = "") -> dict:
    from knowledge import digest
    import ref_learn
    from pick_moments import ask
    rising = []
    tf = ROOT / "state" / "topics.json"
    if cfg.get("use_rising_topics") and tf.exists():
        rising = [t["name"] for t in json.loads(tf.read_text())[:12]]
    seed = random.choice(cfg["niche_topics"])
    prompt = f"""Write a {cfg['length_seconds']['min']}-{cfg['length_seconds']['max']} second faceless Reel script
for "Scale Mindset Daily" (business & mindset, US audience). Theme family: {seed}.
If one of these rising topics gives a natural, non-forced angle, use it: {rising or 'none'}.
Do NOT repeat these recent topics: {recent_topics()}.

{digest(1500)}

{ref_learn.read(['hook', 'psychology', 'script'], 1200)}

Rules: hook_text = the frame-0 on-screen line, 4-9 words, specific and surprising (no "Did you know").
lines = the voiceover, 5-9 short spoken sentences: hook, a precise open question, the idea with ONE concrete
example or number, the payoff, last line loops back to the hook. Plain spoken English, no jargon, no emojis.
facts = every factual claim with a real, well-known source (study author+year, book, company filing). Use ONLY
widely established facts; if unsure, leave it out. caption = 1-2 lines + the CTA "{cfg['cta']}".
hashtags = {cfg['hashtags_max']} targeted ones (no #fyp/#viral).
{avoid}
SPECIFIC + ORIGINAL: name ONE real company or person and ONE exact figure with its year in the first two lines (no 'researchers', no 'a study', no round-number filler); include one unexpected comparison or mechanism the viewer has not heard a hundred times (avoid the usual 'compound interest', 'Warren Buffett', 'Pareto 80/20', 'habits' framing).\nSCHEMA: hook inside the first 3 seconds (line 1); a NEW re-hook (a question, contrast or surprising number) at least every 2 lines (~4 s); the last line answers the hook; where natural it may echo the hook's key word (do not force it).\nPAYOFF RULE: the last line must directly ANSWER the question or tension raised in the hook/line 2 with the concrete answer (a number, name or rule), and reuse one key word of hook_text; never end on a generic motivational line or a plain repeat of the hook.\nANGLE for this draft: {angle or 'your choice'}. EVERY spoken line must be 4-8 words (count them); the hook line opens with a specific number, name or contradiction, never 'Why' or 'How'."""
    return ask(client, prompt, SCRIPT_SCHEMA)


def fact_check(client, sc: dict) -> dict:
    from pick_moments import ask
    # 2026-12-06: the old "hook overpromises" clause made a fallback free model reject all 5 scripts (run 47652716830)
    return ask(client, f"""Fact-check this short video script. Mark ok=false ONLY if a stated claim is factually wrong,
fabricated or misattributed (wrong author/year/number). A punchy hook or a rounded claim is fine: list those in
problems but keep ok=true. Mark ok=true when every named source and number is real and roughly right.
SCRIPT: {json.dumps(sc)}""", CHECK_SCHEMA)


def voice_edge(text: list, wav: Path, cfg: dict) -> bool:
    """Owner-approved (2026-12-10, typed in chat) fallback for the GROWTH account voice only: Microsoft Edge neural voice via edge-tts. False -> caller uses Kokoro."""
    try:
        import asyncio
        import edge_tts
        import numpy as np
        import soundfile as sf
        v = cfg["voice"]; parts, sr = [], 24000

        async def one(line, mp3):
            await edge_tts.Communicate(line, v.get("edge_voice", "en-US-AndrewMultilingualNeural"), rate=v.get("edge_rate", "+6%")).save(mp3)
        for i, line in enumerate(text):
            mp3 = str(wav) + f".{i}.mp3"
            for att in range(4):                       # the endpoint is flaky (close code 1006): retry before falling back
                try:
                    asyncio.run(one(line, mp3)); break
                except Exception:
                    if att == 3: raise
                    time.sleep(2 * (att + 1))
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", str(sr), "-ac", "1", mp3 + ".wav"], check=True)
            s, _ = sf.read(mp3 + ".wav", dtype="float32")
            nz = np.where(np.abs(s) > 0.012)[0]                                  # trim the neural voice's lead/trail silence (keeps 70 ms)
            if len(nz): s = s[max(nz[0] - int(sr * .07), 0): nz[-1] + int(sr * .07)]
            parts += [s, np.zeros(int(sr * (0.42 if line.rstrip().endswith("?") else 0.3)), dtype="float32")]
        sf.write(str(wav), np.concatenate(parts), sr)
        return True
    except Exception as e:  # noqa: BLE001
        print("edge-tts failed, using Kokoro:", str(e)[:120])
        return False


def voice_local(text: list, wav: Path, cfg: dict) -> bool:
    """Owner-liked local human voices (2026-12-18): engine chatterbox | kyutai via scripts/voice_ext.py in the tool venv. False -> caller falls back."""
    eng = cfg["voice"].get("engine")
    py = Path.home() / "tools" / ("chatterbox" if eng == "chatterbox" else "kyutai") / ".venv" / "bin" / "python"
    if eng not in ("chatterbox", "kyutai") or not py.exists():
        return False
    try:
        subprocess.run([str(py), str(ROOT / "scripts" / "voice_ext.py"), eng, str(wav), json.dumps(text)] + ([cfg["voice"].get("kyutai_voice", "marius")] if eng == "kyutai" else []),
                       check=True, timeout=3600)
        return wav.exists()
    except Exception as e:  # noqa: BLE001
        print(f"{eng} voice failed, falling back:", str(e)[:120])
        return False


def voice(text: str, wav: Path, cfg: dict) -> None:
    if voice_local(text, wav, cfg):
        return
    if cfg["voice"].get("engine") in ("edge", "chatterbox", "kyutai") and voice_edge(text, wav, cfg):
        return
    """Kokoro with human pacing: phrase-split at commas/dashes, pause after commas (0.22 s) and sentences (0.38 s), questions slower + a longer beat,
    per-phrase speed jitter around cfg speed (+-0.04), last phrase of a sentence 4% slower (falling delivery), 15 ms fades against clicks."""
    import numpy as np
    import random
    import soundfile as sf
    from kokoro_onnx import Kokoro
    d = Path(os.environ.get("KOKORO_DIR", Path.home() / "tools" / "kokoro"))
    k = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
    v = cfg["voice"]; base = float(v["speed"]); rnd = random.Random(len(" ".join(text)))
    parts, sr = [], 24000
    for line in text:
        ph = [x.strip() for x in re.split(r"(?<=[,;:])\s+|\s+[-\u2014]\s+", line) if x.strip()]
        for j, p in enumerate(ph):
            last = j == len(ph) - 1
            sp = base + rnd.uniform(-0.04, 0.04) - (0.04 if last else 0) - (0.03 if p.endswith("?") else 0)
            s, sr = k.create(p, voice=v["kokoro_voice"], speed=sp, lang="en-us")
            f = int(sr * 0.015); s = s.copy(); s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
            pause = (0.42 if p.endswith("?") else 0.38) if last else 0.22
            parts += [s, np.zeros(int(sr * pause), dtype=s.dtype)]
    sf.write(str(wav), np.concatenate(parts), sr)


def words_of(wav: Path) -> list[dict]:
    import numpy as np
    from faster_whisper import WhisperModel
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segs, _ = WhisperModel("small.en", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True)
    out = []
    for s in segs:
        for w in s.words or []:
            t = w.word.strip()
            if out and (t.startswith("-") or out[-1]["w"].endswith("-") or (len(t) > 1 and t[0] in ",.%" and t[1].isdigit())):      # whisper splits "pre-installed" into "pre" "-installed": caption showed 'PRE -INSTALLED' (QC fail)
                out[-1]["w"] += t; out[-1]["e"] = round(w.end, 3); continue
            out.append({"i": len(out), "w": t, "s": round(w.start, 3), "e": round(w.end, 3)})
    return out


def brain_fix() -> str:
    """Animation fixes the score stage left for `produce` (state/brain.json): fold them into the edit-plan notes, then mark them handled."""
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain
        acts = [e["next_action"] for e in brain.open_actions("produce") if e["next_action"].startswith("animation:")]
        if acts:
            brain.close("produce", "growth run " + os.environ.get("GITHUB_RUN_ID", "local"))
            summ("brain: applying animation fix from the last score: " + acts[-1])
            return " Last reel's animation judge said: " + acts[-1][10:]
    except Exception:  # noqa: BLE001
        pass
    return ""


def summ(msg: str) -> None:
    """One line into the Actions job summary (visible without opening the log) and the log."""
    print(msg)
    f = os.environ.get("GITHUB_STEP_SUMMARY")
    if f:
        with open(f, "a") as h:
            h.write(msg + "\n\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-only", action="store_true", help="stop after building + linting the project")
    a = ap.parse_args()
    from google import genai
    import hf_clip
    import plan_edit
    cfg = yaml.safe_load((ROOT / "config" / "growth.yaml").read_text())
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M")
    work = OUT / stamp
    work.mkdir(parents=True, exist_ok=True)

    import script_score
    REUSE = os.environ.get("ANIM_LOOP")          # animation loop: reuse a stored script+plan (work/growth/<stamp>), zero LLM calls, no queue
    avoid, sc, best = "", (json.loads((ROOT / REUSE / "script.json").read_text()) if REUSE else None), []
    for rnd in range(0 if REUSE else 2):                       # best-of-N: 5 candidates, judge each; if the best is < 8, one more round fed with the judge's fix
        cands = []
        for i in range(3):                 # 3 not 5: free-tier quota is the bottleneck (a forced-run burst drained every provider)
            try:
                c = write_script(client, cfg, avoid, random.choice(ANGLES) + f' (draft {rnd}.{i})')
                r = script_score.score(client, c, f"{work.name}-r{rnd}-{i}")
            except Exception as e:  # noqa: BLE001
                print(f"script candidate failed: {str(e)[:100]}"); continue
            cands.append((r["total"], c, r))
            print(f"candidate {rnd}.{i}: {r['total']}/10 {c['hook_text']} (weakest fix: {r['fix'][:80]})")
        cands.sort(key=lambda x: -x[0])
        best = best + cands
        best.sort(key=lambda x: -x[0])
        if best and best[0][0] >= script_score.THRESHOLD:
            break
        if best:
            b = best[0][1]            # round 2 = targeted rewrite of the best draft with the editor's fix (fresh drafts plateau at ~7)
            avoid = (f"REWRITE THIS DRAFT (scored {best[0][0]}/10; hook {b['hook_text']!r}; lines {b['lines']}) keeping its topic and facts. Editor's instruction: {best[0][2]['fix']} "
                     "Make the weakest part sharper: a concrete name/number, a memorable payoff that loops back to the hook. Lines stay 4-8 words.")
    for tot, c, r in best:                     # highest first; the first that passes the fact check wins
        chk = fact_check(client, c)
        print(f"script {tot}/10: {c['hook_text']} -> {'OK' if chk['ok'] else chk['problems']}")
        if chk["ok"]:
            sc = c
            summ(f"script score {tot}/10 (hook {r['hook']}, loop {r['open_loop']}, specific {r['specificity']}, payoff {r['payoff']}, original {r['originality']}, pacing {r['pacing']}): {r['fix'][:140]}")
            break
    if sc is None:
        print("no script passed the fact check; nothing queued")
        return 1
    (work / "script.json").write_text(json.dumps(sc, indent=1))
    wav = work / "voice.wav"
    voice(sc["lines"], wav, cfg)
    words = words_of(wav)
    dur = words[-1]["e"] + 0.6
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
    moment = {"hook_text": sc["hook_text"], "words": words}
    rules = {"format": {"allowed_layouts": ["kinetic_text", "graphic_full"], "face_min_share": 0, "faceless": True,
                        "notes": "Faceless original Reel: alternate kinetic_text and graphic_full; a graphic for every "
                                 "number or named concept." + brain_fix()}}
    ed = json.loads((ROOT / REUSE / "plan.json").read_text()) if REUSE else plan_edit.plan(moment, timeline, dur, rules, client)
    import obj3d
    n3, t3 = obj3d.bind(ed["segments"])          # Blender 3D objects on the beats (assets/obj3d)
    import scene_plan
    n4 = 0 if REUSE else scene_plan.refine(client, ed["segments"])
    summ(f"3D objects on {n3}/{t3} graphic beats; scene plan fields {n4}")
    (work / "plan.json").write_text(json.dumps(ed, indent=1))
    print(f"format {ed['format_id']}: " + ", ".join(s["layout"] for s in ed["segments"]))
    def render_and_check(out_mp4: str):
        try:
            info = hf_clip.render_clip(str(wav), timeline, chunks, dur, ed["segments"], out_mp4,
                                       keep_project=str(work / "project"), hook_text=sc["hook_text"], build_only=a.build_only, preview_gate=not REUSE)
        except RuntimeError as e:
            if "preview gate" not in str(e) or os.environ.get("_GATE_RETRY"):
                summ(f"growth reel: {str(e)[:300]}"); raise
            summ("preview gate failed on the first style; retrying once with another recipe: " + str(e)[:200])
            import styles
            os.environ["_GATE_RETRY"] = "1"; os.environ["CLIP_STYLE"] = random.choice(list(styles.recipes()))
            info = hf_clip.render_clip(str(wav), timeline, chunks, dur, ed["segments"], out_mp4,
                                       keep_project=str(work / "project"), hook_text=sc["hook_text"], build_only=a.build_only, preview_gate=not REUSE)
        if a.build_only:
            return info, None
        qc = subprocess.run([sys.executable, str(ROOT / "pipeline" / "frame_qc.py"), out_mp4], capture_output=True, text=True)
        print(qc.stdout.strip())
        return info, qc.returncode
    out_mp4 = str(work / "reel.mp4")
    info, qrc = render_and_check(out_mp4)
    if a.build_only:
        r = subprocess.run(["npx", "-y", "hyperframes", "lint"], cwd=work / "project", capture_output=True, text=True)
        tail = [ln for ln in (r.stdout + r.stderr).splitlines() if "error(s)" in ln or "✗" in ln]
        print("lint:", "; ".join(tail) or "ok")
        print(f"built (no video): {work}")
        return 0
    if qrc and not os.environ.get("_QC_RETRY"):          # QC fail: re-render once with another recipe + palette instead of throwing the reel away
        import styles
        os.environ["_QC_RETRY"] = "1"; os.environ["CLIP_STYLE"] = random.choice([k for k in styles.recipes() if k.startswith("ref-")] or list(styles.recipes()))
        summ("frame QC failed; re-rendering once with style " + os.environ["CLIP_STYLE"])
        info, qrc = render_and_check(out_mp4)
    if qrc:
        print("QC failed; not queued")
        return 1
    mu = dict(cfg.get("music") or {})
    mu_credit = ""
    if mu.get("tracks"):                                       # rotate the CC-BY pool (gain calibrated so the bed sits ~-9 dB under the voice like the refs)
        mu.update(mu["tracks"][sum(map(ord, stamp)) % len(mu["tracks"])])
    if mu.get("track") and (ROOT / "assets" / "music" / mu["track"]).exists() and not REUSE:    # CC-BY bed under the voice (growth account only; licence in state/asset_sources.json)
        tmp = out_mp4 + ".mu.mp4"
        sys.path.insert(0, str(ROOT / "pipeline")); import sound
        mfile = str(ROOT / "assets" / "music" / mu["track"])
        if sound.mix_growth(out_mp4, mfile, mu.get("gain", 0.2), [x["t"] for x in (info or {}).get("segments", [])],
                            [x["s"] for x in timeline if x.get("key")]):          # ducked bed + whooshes on layout changes + pops on numbers
            mu_credit = mu.get("credit", "")
        else:                                                                       # fallback: flat bed
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out_mp4, "-stream_loop", "-1", "-i", mfile, "-filter_complex",
                                f"[1:a]volume={mu.get('gain', 0.2)},afade=t=in:d=1[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14[a]", "-map", "0:v", "-map", "[a]",
                                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", tmp], capture_output=True, text=True)
            if r.returncode == 0:
                os.replace(tmp, out_mp4); mu_credit = mu.get("credit", "")
            else:
                print("music mix failed, posting without:", r.stderr[-120:])
    try:                                   # deterministic gate (scripts/reel_gate.py, thresholds calibrated on the reference reels): logged + shown, advisory until tuned
        g = subprocess.run([sys.executable, str(ROOT / "scripts" / "reel_gate.py"), "check", out_mp4], capture_output=True, text=True)
        gj = json.loads((g.stdout.strip().splitlines() or ["{}"])[-1] or "{}")
        summ(f"reel gate: {'PASS' if gj.get('pass') else 'FAIL ' + '; '.join(gj.get('fails', []))} {gj.get('metrics', {})}")
    except Exception as e:  # noqa: BLE001
        print("reel gate skipped:", str(e)[:100])
    if REUSE:
        print(f"ANIM_LOOP done: {out_mp4}"); return 0
    try:                                   # colour gate (pipeline/palette.py): a single-hue render is rejected
        import palette
        nh, frac = palette.hue_spread(out_mp4)
        summ(f"colour spread: {nh} hue families, {frac:.1%} saturated pixels")
        if nh < 2:
            summ("colour gate FAILED (single hue); not queued"); return 1
    except Exception as e:  # noqa: BLE001
        print("colour gate skipped:", str(e)[:100])
    try:                                   # animation score vs a matched outlier recipe (free VLM); below threshold -> one re-render with the best-scoring ref style
        import anim_score
        st = Path(out_mp4 + ".style").read_text() if Path(out_mp4 + ".style").exists() else ""
        sc1 = anim_score.score(out_mp4, st, f"growth_{stamp}")
        summ(f"animation score {sc1['total']}/10 (style {st or 'none'}): {sc1['fix']}")
        if sc1["total"] < anim_score.THRESHOLD:
            log = [x for x in json.loads(anim_score.LOG.read_text()) if x["style"].startswith("ref-") and x["style"] != st]
            best = max(log, key=lambda x: x["total"])["style"] if log else ""
            if best:
                os.environ["CLIP_STYLE"] = best
                out2 = str(work / "reel_v2.mp4")
                info2, qrc2 = render_and_check(out2)
                if not qrc2:
                    sc2 = anim_score.score(out2, best, f"growth_{stamp}_v2")
                    summ(f"animation re-render with {best}: {sc2['total']}/10 (was {sc1['total']})")
                    if sc2["total"] > sc1["total"]:
                        out_mp4, info = out2, info2
    except Exception as e:  # noqa: BLE001 - unscored, never a reason to drop a reel
        summ("animation score skipped: " + repr(e)[:300])
    caption = f"{sc['caption']}\n\n" + " ".join(sc["hashtags"][:cfg["hashtags_max"]]) + (("\n\n" + mu_credit) if mu_credit and not REUSE else "")
    (work / "caption.txt").write_text(caption)
    q = json.loads(QUEUE.read_text()) if QUEUE.exists() else []
    q.append({"id": f"growth_{stamp}", "topic": sc["topic"], "hook": sc["hook_text"], "file": out_mp4,
              "caption_file": str(work / "caption.txt"), "status": "ready", "created": stamp, "style": (Path(out_mp4 + ".style").read_text() if Path(out_mp4 + ".style").exists() else "none"), **info})
    QUEUE.write_text(json.dumps(q, indent=1))
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain
        brain.log("produce", f"growth reel growth_{stamp}", "publish: post in a US window", to="publish")
    except Exception:  # noqa: BLE001 - the conductor must never break a stage
        pass
    print(f"queued growth_{stamp}")
    return 0


if __name__ == "__main__":
    # a failed 360p preview gate (e.g. wrong stat text) wastes only this topic: write a fresh script, up to 3 builds
    for _try in range(3):
        os.environ.pop("_GATE_RETRY", None)
        if _try:
            os.environ.pop("CLIP_STYLE", None)
        try:
            sys.exit(main())
        except RuntimeError as e:
            if "preview gate" not in str(e) or _try == 2:
                raise
            print(f"build {_try + 1} failed the preview gate, writing a new script")
