"""Production orchestrator: keeps finished, checked clips ready for every active campaign. Runs on the Mac
(mac_helper.py calls it hourly); every step is resumable, so a crash or a closed laptop just continues next run.

For each campaigns/<name>/rules.yaml with approved_by_owner: true and no `status: paused`:
  1. source  : next video from sources.video_list / provided_files not yet used (yt-dlp, campaign-given links
               only; files cached in campaigns/<name>/source/)
  2. transcribe (faster-whisper)                -> work/<id>.transcript.json
  3. moments  (pick_moments.py + hook critic)   -> work/<campaign>/<id>.moments.json
  4. render   (render.py, HyperFrames engine, trend-picked format, campaign `format:` rules)
  5. QC       (frame_qc.py; failed clips are re-rendered once with another hook style, then dropped)
  6. queue    : drafts_need_preapproval -> state/draft_queue.json (Claude task uploads the draft)
               else                      -> state/post_queue.json  (posting task posts at US evening times)
Keeps `buffer` clips ready per campaign (config below) so posting never waits on rendering.
State: state/production.json (what was done per source video and clip).

  python scripts/produce.py               # one pass over all campaigns
  python scripts/produce.py --dry-run     # show what it would do
  python scripts/produce.py --campaign jason-wojo --max-clips 2
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import random
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CLOUD = bool(os.environ.get("CLOUD_PRODUCE"))     # GitHub Actions: sources come from release `sources`, clips go to release `clips`
PY = sys.executable if CLOUD else str(ROOT / ".venv" / "bin" / "python")
STATE = ROOT / "state"
PROD = STATE / "production.json"
BUFFER = 4                  # ready clips to keep per campaign
LOCK = ROOT / "work" / ".produce.lock"
LOOK_DEFAULT = {"clean_blue": 1.0, "pop_banner": 1.0, "zoom_hook": 1.0, "headline_bar": 1.5}   # owner-approved 2026-12-03; pipeline/hf_clip.LOOKS


T_START = time.time()
DEADLINE_S = int(os.environ.get("PRODUCE_DEADLINE_S", "0"))     # cloud: stop before the job timeout (0 = no limit)


def time_left() -> float:
    return DEADLINE_S - (time.time() - T_START) if DEADLINE_S else 1e9


def log(msg: str) -> None:
    print(f"{datetime.now():%H:%M:%S} {msg}", flush=True)


def load(p: Path, default):
    return json.loads(p.read_text()) if p.exists() else default


def run(args: list[str], timeout: int = 3600) -> subprocess.CompletedProcess:
    log("$ " + " ".join(str(a) for a in args[:6]) + (" ..." if len(args) > 6 else ""))
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout, cwd=ROOT)


from sources import download, fetchable, is_youtube, video_id, proxy_ok, proxy_primary  # noqa: E402


def active_campaigns(only: str | None) -> list[tuple[str, dict]]:
    out = []
    for f in sorted((ROOT / "campaigns").glob("*/rules.yaml")):
        name = f.parent.name
        if name.startswith("_") or (only and name != only):
            continue
        r = yaml.safe_load(f.read_text()) or {}
        if r.get("status") == "paused" or not (r.get("campaign") or {}).get("approved_by_owner"):
            continue
        out.append((name, r))
    return out


def ready_count(name: str) -> int:
    q = load(STATE / "draft_queue.json", []) + load(STATE / "post_queue.json", [])
    return sum(1 for x in q if x["campaign"] == name and x["status"] in ("ready", "draft_pending", "approved"))


def week_quota(name: str) -> tuple[int, int]:
    """(quota, made in last 7 days): config weekly_clips split over active campaigns by ranking score (rate x budget x fit), min 1 each."""
    import yaml as _y
    total = (_y.safe_load((ROOT / "config" / "autopilot.yaml").read_text()) or {}).get("weekly_clips", 22)
    rk = sorted((STATE / "campaigns").glob("ranking-*.json"))
    sc = {c["slug"]: max(c.get("score", 0), 0.5) for c in (json.loads(rk[-1].read_text()) if rk else [])}
    act = [n for n, _ in active_campaigns(None)]
    w = {n: next((v for k, v in sc.items() if n in k or k in n), 1.0) for n in act}
    quota = max(1, round(total * w.get(name, 1.0) / (sum(w.values()) or 1)))
    f = STATE / "produced.jsonl"
    cut = time.time() - 7 * 86400
    made = sum(1 for ln in (f.read_text().splitlines() if f.exists() else []) if json.loads(ln)["campaign"] == name and json.loads(ln)["ts"] > cut)
    return quota, made


def produce(name: str, rules: dict, prod: dict, max_clips: int, dry: bool) -> int:
    camp = prod.setdefault(name, {"sources": {}})
    quota, made_wk = week_quota(name)
    need = min(max_clips, BUFFER - ready_count(name), quota - made_wk)
    if need <= 0:
        log(f"{name}: buffer full or weekly quota reached ({made_wk}/{quota})"); return 0
    srcs = [u for u in (rules.get("sources") or {}).get("video_list", []) + (rules.get("sources") or {}).get("provided_files", [])
            if fetchable(u)]           # only downloadable videos (not docs / folders)
    todo = [u for u in srcs if camp["sources"].get(video_id(u), {}).get("status") != "exhausted"]
    if not todo:
        log(f"{name}: all sources used; the campaign scout should add new ones"); return 0
    url = todo[0]
    vid = video_id(url)
    st = camp["sources"].setdefault(vid, {"url": url, "status": "new", "clips_made": 0, "used_ranges": []})
    log(f"{name}: source {vid} ({st['status']}), need {need} clip(s)")
    if dry:
        return 0
    src_dir = ROOT / "campaigns" / name / "source"
    src_dir.mkdir(parents=True, exist_ok=True)
    mp4 = src_dir / f"{vid}.mp4"
    proxy_mode = False
    if not mp4.exists() and CLOUD and not is_youtube(url):   # Twitch/Rumble/archive.org/Drive: the cloud fetches them itself (no cookies, no Mac)
        err = download(url, mp4, 1800)
        if err:
            st["status"] = "download_failed"; st["error"] = err; log(f"{name}: direct download failed: {err}"); return 0
    force_px = bool(os.environ.get("FORCE_PROXY_TEST")) and is_youtube(url) and proxy_ok() and not mp4.exists()   # test switch: ignore the Mac-uploaded copy
    if force_px:
        proxy_mode = True; log(f"{name}: FORCE_PROXY_TEST: proxy mode for {vid}")
    if not mp4.exists() and CLOUD and not force_px:                       # YouTube blocks GitHub IPs: the Mac uploaded the file (fetch_sources.py)
        r = run(["gh", "release", "download", "sources", "--pattern", f"{name}__{vid}.mp4", "--dir", str(src_dir), "--clobber"])
        if r.returncode or not (src_dir / f"{name}__{vid}.mp4").exists():
            if not (is_youtube(url) and proxy_ok()):
                log(f"{name}: source {vid} not uploaded yet (Mac fetch pending)"); return 0
            proxy_mode = True                            # owner-approved proxy fallback: audio now, only the picked clip ranges later
            log(f"{name}: source {vid} not uploaded: proxy mode")
        else:
            (src_dir / f"{name}__{vid}.mp4").rename(mp4)
    if not mp4.exists() and not proxy_mode:
        r = run([str(ROOT / ".venv" / "bin" / "yt-dlp"), "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
                 "--merge-output-format", "mp4", "-o", str(mp4), url], timeout=3600)
        if r.returncode or not mp4.exists():
            st["status"] = "download_failed"; st["error"] = r.stderr[-300:]; return 0
    tr = ROOT / "work" / f"{vid}.transcript.json"
    media = mp4
    if force_px:
        tr.unlink(missing_ok=True)                       # test: prove the proxy audio download, not the cached transcript
    if proxy_mode and not tr.exists():
        media = src_dir / f"{vid}.m4a"
        err = download(url, media, 1800, via_proxy=proxy_primary(), audio=True)   # default: direct try first, proxy only after the bot check (owner exception)
        if err:
            st["status"] = "download_failed"; st["error"] = err; log(f"{name}: proxy audio download failed: {err}"); return 0
    if not tr.exists():
        hint = ", ".join((rules.get("creator") or {}).get("names", [])) or (rules.get("campaign") or {}).get("name", "")
        dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(media)],
                        timeout=60).stdout.strip() or 0)
        if CLOUD and dur > 2400:                         # a 1 h+ podcast does not transcribe inside the 40 min job limit
            st["status"] = "exhausted"; st["error"] = f"too long for cloud ({dur / 60:.0f} min)"
            log(f"  {vid}: {dur / 60:.0f} min, too long for cloud: skipped"); return 0
        model = "small.en" if (CLOUD or dur > 1800) else "medium.en"   # cloud: medium.en took 19 min per 15 min source on 4 CPUs   # long sources: ~3x faster, captions still good
        t0 = time.time()
        r = run([PY, "pipeline/transcribe.py", str(media), str(tr), model, hint], timeout=7200)
        log(f"  transcribed {dur / 60:.0f} min with {model} in {time.time() - t0:.0f}s")
        if r.returncode:
            st["status"] = "transcribe_failed"; st["error"] = r.stderr[-300:]; return 0
    wdir = ROOT / "work" / name
    wdir.mkdir(parents=True, exist_ok=True)
    moments = wdir / f"{vid}.moments.json"
    excl = [f"{a / 60:.2f}-{b / 60:.2f}" for a, b in st["used_ranges"]]
    r = run([PY, "pipeline/pick_moments.py", str(tr), str(ROOT / "campaigns" / name / "rules.yaml"), str(moments),
             "--n", str(need * 2 if CLOUD else need), *(["--exclude", *excl] if excl else [])], timeout=1300)
    ms = json.loads(moments.read_text()) if moments.exists() and not r.returncode else []
    if not ms:
        if r.returncode or CLOUD:
            log(f"  pick_moments rc={r.returncode}: {(r.stderr or '')[-2500:]}")
        if r.returncode:                                 # a crash (LLM down/quota) is not "no good moments": retry next run
            return 0
        st["status"] = "exhausted"; log(f"{name}: no more good moments in {vid}"); return 0
    made = 0
    qc_fails = [0]
    sys.path.insert(0, str(ROOT / "scripts"))
    import power
    lw = {**LOOK_DEFAULT, **load(STATE / "look_weights.json", {}).get(name, {})}   # learned per campaign (learn.py)
    for i, m in enumerate(ms):
        if made >= need:                                # cloud asks for 2x candidates: QC rejects many (watermarks, caption glitches)
            break
        if time_left() < 900:                           # cloud: a render can take 11 min; stop cleanly so queues + caches are saved
            log("  not enough time left for another render: stopping"); break
        src, mfile, idx = str(mp4), moments, i
        if proxy_mode:                                  # fetch only this clip (+3 s padding each side); shift all times to the section start
            off = max(0.0, m["start"] - 3)
            sec = src_dir / f"{vid}_{int(m['start'])}.mp4"
            err = download(url, sec, section=(int(off), int(m["end"] + 3)), via_proxy=proxy_primary())
            if err:
                log(f"  proxy section download failed: {err}")
                if not proxy_ok():
                    break
                continue
            sh = {**m, **{k: m[k] - off for k in ("start", "end", "hook_start", "hook_end", "payoff_at") if k in m},
                  "words": [{**w, "s": w["s"] - off, "e": w["e"] - off} for w in m["words"]]}
            mfile = wdir / f"{vid}_{int(m['start'])}.shifted.json"
            mfile.write_text(json.dumps([sh])); src, idx = str(sec), 0
        look = random.choices(list(lw), weights=list(lw.values()))[0]
        ok, why = (True, "") if CLOUD else power.ok()
        if not ok:                                      # battery dropped: stop between clips, resume later
            log(f"  {why}"); break
        cid = f"{name}_{vid}_{int(m['start'])}"
        out = ROOT / "campaigns" / name / "clips" / f"{cid}.mp4"
        out.parent.mkdir(parents=True, exist_ok=True)
        ok = False
        for attempt, style in enumerate([m["hook_style"], "bold_line"][:2]):
            t0 = time.time()
            r = run([PY, "pipeline/render.py", src, str(mfile), str(idx), str(out), "--style", style,
                     "--look", look, "--rules", str(ROOT / "campaigns" / name / "rules.yaml")], timeout=3600)
            log(f"  rendered {cid} in {time.time() - t0:.0f}s")
            if r.returncode:
                log(f"  render failed: {r.stderr[-200:]}"); continue
            if (rules.get("music") or {}).get("mode") == "royalty_free":     # synthesized SFX + bed, only where rules allow music
                try:
                    sys.path.insert(0, str(ROOT / "pipeline"))
                    import sound
                    sound_profile = random.choices(list(sound.PROFILES), weights=[load(STATE / "sound_weights.json", {}).get(name, {}).get(k, 1.0) for k in sound.PROFILES])[0]
                    sound.add_sound(str(out), str(out), sound_profile)
                except Exception as e:  # noqa: BLE001 - sound is a bonus, never block a clip
                    log(f"  sound skipped: {str(e)[:120]}")
            q = run([PY, "pipeline/frame_qc.py", str(out), "--moment", str(mfile), "--index", str(idx),
                     "--rules", str(ROOT / "campaigns" / name / "rules.yaml")], timeout=900)
            if q.returncode == 0:
                ok = True; break
            log(f"  QC failed (try {attempt + 1}): {q.stdout[-200:]}")
            qc_fails[0] += 1
            if re.search(r"(?i)subtitle", q.stdout) and attempt == 1:     # burned-in foreign subtitles are in the SOURCE: every clip from it fails
                st["status"] = "exhausted"; st["error"] = "source has hard-coded subtitles"
                log(f"  {vid}: hard-coded subtitles in the source, marked exhausted"); return made
        st["used_ranges"].append([m["start"], m["end"]])
        if not ok:
            continue
        mention = " ".join((rules.get("clip") or {}).get("required_mentions", []))
        tags = " ".join(((rules.get("clip") or {}).get("required_hashtags") or [])
                        + ((rules.get("clip") or {}).get("recommended_hashtags") or [])[:4])
        cta = (rules.get("clip") or {}).get("caption_cta", "")        # e.g. Perplexity brief: caption needs "Perplexity" + a "gotta try this" CTA
        caption = f"{m.get('title', m['hook_text'])} {mention}{(' - ' + cta) if cta else ''}\n\n{tags}".strip()
        item = {"id": cid, "campaign": name, "file": str(out), "caption": caption, "hook": m["hook_text"],
                "hook_style": m["hook_style"], "formula": m.get("formula", ""), "style": (Path(str(out) + ".style").read_text() if Path(str(out) + ".style").exists() else "none"), "look": look, "sound": locals().get("sound_profile", ""), "source": vid, "start": m["start"], "end": m["end"],
                "created": datetime.now(timezone.utc).isoformat(timespec="minutes"),
                "beats": load(out.with_suffix(".report.json"), {}).get("beats", [])}
        if (rules.get("workflow") or {}).get("drafts_need_preapproval"):
            qf, item["status"] = STATE / "draft_queue.json", "ready"
        else:
            qf, item["status"] = STATE / "post_queue.json", "ready"
        if CLOUD:                                        # the runner disappears: keep the clip in the release, post_next fetches it
            item["file"] = f"work/release/{cid}.mp4"
            (ROOT / "work").mkdir(exist_ok=True)
            (ROOT / "work" / f"{cid}.txt").write_text(caption)
            run(["gh", "release", "upload", "clips", str(out), str(ROOT / "work" / f"{cid}.txt"), "--clobber"])
            item["uploaded"] = True
        q = load(qf, [])
        q.append(item)
        qf.write_text(json.dumps(q, indent=1))
        made += 1
        with open(STATE / "produced.jsonl", "a") as pj:
            pj.write(json.dumps({"campaign": name, "id": cid, "ts": time.time()}) + "\n")
        st["clips_made"] += 1
        log(f"  queued {cid} -> {qf.name}")
    try:
        sys.path.insert(0, str(ROOT / "scripts")); import brain
        brain.close("produce")
        brain.log("produce", f"{name}: made {made} clip(s) from {vid}", "measure retention at 6-48 h (early_signals)", to="early_signals")
    except Exception:  # noqa: BLE001 - the conductor never blocks production
        pass
    st["status"] = "in_use"
    (STATE / "produce_last.json").write_text(json.dumps(
        {"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "made": made, "qc_failed": qc_fails[0]}))
    return made


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--campaign"); ap.add_argument("--max-clips", type=int, default=3)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    lock = open(LOCK, "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)        # never two productions at once
    except BlockingIOError:
        log("another production run is active"); return 0
    STATE.mkdir(exist_ok=True)
    prod = load(PROD, {})
    total = 0
    for name, rules in active_campaigns(a.campaign):
        if time_left() < 900:
            log("deadline near: remaining campaigns wait for the next run"); break
        try:
            total += produce(name, rules, prod, a.max_clips, a.dry_run)
        except Exception as e:  # noqa: BLE001 - one campaign failing must not stop the others
            log(f"{name}: error {e}")
            prod.setdefault(name, {}).setdefault("errors", []).append(f"{datetime.now():%F %H:%M} {str(e)[:200]}")
        if not a.dry_run:
            PROD.write_text(json.dumps(prod, indent=1))
    log(f"done: {total} new clip(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
