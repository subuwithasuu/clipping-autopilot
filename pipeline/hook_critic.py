"""Hook critic: a second, sceptical "viewer" pass over each picked moment.

For every candidate clip, Gemini plays a cold US viewer scrolling Reels/Shorts. It looks at what they would see
and hear in the first 2 seconds (the on-screen hook text plus the opening words for the hook style), scores it,
names the exact moments they'd swipe away, and rewrites the hook text when it's weak. Every rewrite is checked
against the transcript, so it can't drift into claims the speaker never made. Up to 3 rounds; the best version
wins. Clips that stay under the bar are marked fail and the picker drops them.

Used by pick_moments.py (on by default) and on its own:
  python pipeline/hook_critic.py work/moments.json [--rounds 3]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

PASS = {"stop_scroll": 8, "curiosity": 7, "clarity": 7}     # all must be met
CRITIC_SCHEMA = {"type": "OBJECT", "properties": {
    "stop_scroll": {"type": "INTEGER"}, "curiosity": {"type": "INTEGER"}, "clarity": {"type": "INTEGER"},
    "payoff": {"type": "INTEGER"}, "first_2s_what_viewer_gets": {"type": "STRING"},
    "swipe_risks": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "at_s": {"type": "NUMBER"}, "why": {"type": "STRING"}}}},
    "rewrites": {"type": "ARRAY", "items": {"type": "STRING"}},
    "better_style": {"type": "STRING", "enum": ["keep", "cold_open", "bold_line", "open_loop"]},
    "notes": {"type": "STRING"},
    "formula": {"type": "STRING"}},
    "required": ["stop_scroll", "curiosity", "clarity", "payoff", "first_2s_what_viewer_gets", "swipe_risks",
                 "rewrites", "better_style", "notes"]}
FAITH_SCHEMA = {"type": "OBJECT", "properties": {"checks": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "text": {"type": "STRING"}, "faithful": {"type": "BOOLEAN"}, "reason": {"type": "STRING"}}}}},
    "required": ["checks"]}


from knowledge import digest  # noqa: E402


def learnings() -> str:
    f = ROOT / "state" / "learnings.md"
    return f.read_text()[:3000] if f.exists() else "(no results yet)"


def opening(m: dict) -> str:
    """What the viewer hears first, by hook style."""
    words = m.get("words") or []
    if m.get("hook_style") == "cold_open":
        return m.get("hook_line", "")
    return " ".join(w["w"] for w in words if w["s"] - m["start"] <= 3.0)


def passed(c: dict) -> bool:
    return all(c.get(k, 0) >= v for k, v in PASS.items())


def total(c: dict) -> int:
    return c["stop_scroll"] * 2 + c["curiosity"] * 2 + c["clarity"] + c["payoff"]


def formula_ids() -> str:
    try:
        import yaml
        return ", ".join(f["id"] for f in yaml.safe_load(open(ROOT / "config" / "hook_formulas.yaml"))["formulas"])
    except Exception:  # noqa: BLE001
        return ""


def critique(client, m: dict, rounds: int = 3, log=print) -> dict:
    from pick_moments import ask, best_of
    words = " ".join(w["w"] for w in m.get("words") or [])
    rel = lambda t: round(t - m["start"], 1)  # noqa: E731
    best_text, best, history = m["hook_text"], None, []
    for rnd in range(1, rounds + 1):
        prompt = f"""You are a US viewer, 25-45, into business and money, scrolling Instagram Reels at night. You
give a clip about 1.5 seconds before swiping. Judge this clip honestly; most clips are weak.

ON-SCREEN HOOK TEXT (first 2 s, big): "{best_text}"
HOOK STYLE: {m['hook_style']} (cold_open = the strongest line plays first, then the clip starts;
  bold_line = clip starts on its strongest line; open_loop = it opens a question answered at {rel(m['payoff_at'])} s)
WHAT YOU HEAR IN THE FIRST 2-3 s: "{opening(m)}"
PAYOFF LINE (at {rel(m['payoff_at'])} s of {rel(m['end'])} s): "{m.get('payoff_line', '')}"
FULL CLIP TRANSCRIPT: "{words}"

WHAT PAST CLIPS TAUGHT US:
{learnings()}

RESEARCH-BACKED RULES (judge against these):
{digest(1500)}

Score 1-10: stop_scroll (would you stop?), curiosity (is there a question you need answered?), clarity (do you get
it without knowing who this is?), payoff (is the question really answered?). Say in one line what the viewer gets
in the first 2 s. List swipe_risks: the seconds (from clip start) where you'd lose interest, and why.
Then write 3 rewrites of the hook text, 5-10 words, plain words, no emojis, that would score higher. They must only
restate what the speaker actually says in this transcript: no invented numbers, results or promises. Use a
specific detail, a contrast, or an unanswered question. Prefer rewrites that open stakes or a big question (dopamine loop: stakes -> big question -> head fake -> payoff) without giving the payoff away. Say if another hook style fits better ("keep" if not). Also name in "formula" the ONE hook formula id the (best) hook text uses, from: {formula_ids()}."""
        c = best_of(client, prompt, CRITIC_SCHEMA, "critique one short-form hook and write stronger, faithful rewrites",
                    valid=lambda r: all(k in r for k in CRITIC_SCHEMA["required"]), only_if=(rnd == 1))
        c["hook_text"] = best_text
        for k in CRITIC_SCHEMA["required"]:                   # weak fallback models drop fields in later rounds
            c.setdefault(k, [] if k in ("rewrites", "swipe_risks") else 0 if k in ("stop_scroll", "curiosity", "clarity", "payoff") else "keep" if k == "better_style" else "")
        history.append({k: c.get(k, "") for k in ("hook_text", "stop_scroll", "curiosity", "clarity", "payoff", "notes")})
        if best is None or total(c) > total(best):
            best = c
        log(f"    critic round {rnd}: \"{best_text}\" -> scroll {c['stop_scroll']} curiosity {c['curiosity']} "
            f"clarity {c['clarity']} payoff {c['payoff']}")
        if passed(c) or rnd == rounds or not c["rewrites"]:
            break
        chk = ask(client, f"""Transcript of a clip: "{words}"
For each on-screen hook text, is it FAITHFUL to what is said (no overstatement, no invented facts, no claims the
speaker didn't make)? {json.dumps(c['rewrites'])}""", FAITH_SCHEMA)
        ok = [x["text"] for x in chk["checks"] if x.get("faithful")]
        if not ok:
            log("    no faithful rewrite, stopping")
            break
        best_text = ok[0]           # critic lists its strongest rewrite first
    m["hook_text"] = best["hook_text"]
    m["formula"] = str(best.get("formula", ""))[:30]            # which formula the hook used: early_signals.py weighs formulas by retention
    m["critic"] = {"pass": passed(best), "total": total(best), "first_2s": best["first_2s_what_viewer_gets"],
                   "swipe_risks": best["swipe_risks"], "better_style": best["better_style"], "rounds": history}
    if best["better_style"] not in ("keep", m["hook_style"]):
        rel_hook = m["hook_start"] - m["start"]
        rel_pay = (m["payoff_at"] - m["start"]) / max(m["end"] - m["start"], 1)
        s = best["better_style"]
        if (s == "cold_open" and rel_hook >= 8) or (s == "open_loop" and rel_pay >= 0.7) or s == "bold_line":
            m["critic"]["style_changed_from"] = m["hook_style"]
            m["hook_style"] = s
    return m


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("moments"); ap.add_argument("--rounds", type=int, default=3)
    a = ap.parse_args()
    from dotenv import load_dotenv
    from google import genai
    load_dotenv(ROOT / ".env")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    ms = json.load(open(a.moments))
    for i, m in enumerate(ms):
        print(f"clip {i + 1}: {m['hook_style']} \"{m['hook_text']}\"")
        critique(client, m, a.rounds)
        print(f"  -> {'PASS' if m['critic']['pass'] else 'FAIL'} \"{m['hook_text']}\" ({m['hook_style']})")
    json.dump(ms, open(a.moments, "w"), indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
