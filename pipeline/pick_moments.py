"""Pick the best clip moments with Gemini, following docs/editing-spec.md.

Usage: pick_moments.py TRANSCRIPT.json RULES.yaml OUT.json [--exclude MIN-MIN ...] [--n 3]
Output: list of moments with start/end, hook line, payoff, hook style, 3 hook-text options (truth-checked),
corrected caption words and key-word indices.
"""
import argparse
import json
from pathlib import Path
import os
import re
import sys
import time

import yaml
from dotenv import load_dotenv
from google import genai
from google.genai import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))
MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-3.5-flash-lite"]  # same as Pinterest


def clean_w(w):
    return re.sub(r"[^\w$]", "", w).lower()


_DEAD_P: dict = {}      # (provider, model) that rate-limited / timed out in this process
_DEAD: set = set()      # models that failed in this process
_T0 = time.time()
CHUNK_CHARS = int(os.environ.get("PICK_CHUNK_CHARS", "9000"))
BUDGET_S = int(os.environ.get("PICK_BUDGET_S", "700"))   # one source must not eat the 30-min cap (cloud run 47368047533 hung 30 min on a Wojo source)


def formulas_text() -> str:
    """config/hook_formulas.yaml as one prompt line (+ the best performers from state/formula_weights.json)."""
    try:
        fs = yaml.safe_load(open(os.path.join(ROOT, "config", "hook_formulas.yaml")))["formulas"]
        wf = os.path.join(ROOT, "state", "formula_weights.json")
        w = json.load(open(wf)) if os.path.exists(wf) else {}
        best = ", ".join(sorted(w, key=w.get, reverse=True)[:3]) if w else ""
        return "; ".join(f"{f['id']} ({f['how'].split('.')[0]})" for f in fs) + (f". BEST SO FAR: {best}" if best else "")
    except Exception:  # noqa: BLE001
        return ""


_Q = {}


def _quota(kind: str, who: str):
    """Daily per-provider counts of ok/429 calls -> state/llm_quota.json (written at exit)."""
    if not _Q:
        import atexit

        def _dump():
            f = Path(ROOT) / "state" / "llm_quota.json"
            try:
                d = json.loads(f.read_text()) if f.exists() else {}
                day = d.setdefault(time.strftime("%Y-%m-%d", time.gmtime()), {})
                for k, n in _Q.items():
                    day[k] = day.get(k, 0) + n
                f.write_text(json.dumps(dict(sorted(d.items())[-14:]), indent=1))
            except OSError:
                pass
        atexit.register(_dump)
    _Q[f"{who}:{kind}"] = _Q.get(f"{who}:{kind}", 0) + 1


def ask(client, prompt, schema):
    """Try each model; on a free-tier rate limit (429) wait once and retry before moving on."""
    last = None
    ck = _cache_key(prompt, schema)
    if ck and (hit := _cache_get(ck)) is not None:
        print("  cache hit", file=sys.stderr)
        return hit
    out = _ask(client, prompt, schema)
    if ck:
        _cache_put(ck, out)
    return out


def _cache_key(prompt, schema):
    import hashlib
    return hashlib.sha1((prompt + json.dumps(schema, sort_keys=True)).encode()).hexdigest() if isinstance(prompt, str) else None


def _cache_get(k):
    f = Path(ROOT) / "work" / "llm_cache" / f"{k}.json"     # work/llm_cache is kept by the cloud-produce actions cache
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def _cache_put(k, out):
    d = Path(ROOT) / "work" / "llm_cache"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{k}.json").write_text(json.dumps(out))


def _ask(client, prompt, schema):
    last = None
    if time.time() - _T0 > BUDGET_S:
        raise SystemExit(f"LLM time budget ({BUDGET_S}s) used up")
    print(f"  [{time.time() - _T0:.0f}s] ask", file=sys.stderr, flush=True)
    if os.environ.get("LLM_LOCAL_ONLY"):                                   # Mac-only: no cloud quota used
        if not isinstance(prompt, str):
            raise SystemExit("LLM_LOCAL_ONLY: only text prompts can run locally")
        return ask_local(prompt, schema)
    if isinstance(prompt, str):                 # tier 1: OmniRoute (skipped silently if no key / not reachable)
        try:
            out = ask_omniroute(prompt, schema)
            if out is not None:
                return out
        except Exception as e:  # noqa: BLE001
            print(f"  omniroute skipped: {str(e)[:80]}", file=sys.stderr)
    for m in MODELS:
        if m in _DEAD:                          # failed earlier in this run: don't pay for it again (cloud run lost 20 min to this)
            continue
        for attempt in range(2):
            try:
                r = client.models.generate_content(
                    model=m, contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json",
                                                       response_schema=schema, temperature=0.4))
                _quota("ok", "gemini")
                return json.loads(r.text)
            except Exception as e:  # noqa: BLE001 - retry or try the next model
                last = e
                print(f"  {m} failed: {str(e)[:120]}", file=sys.stderr)
                if "429" in str(e) and "quota" not in str(e).lower() and attempt == 0:   # real rate limit: wait; exhausted quota: fail fast
                    time.sleep(25)
                    continue
                _DEAD.add(m)
                break
    if isinstance(prompt, str):                 # Gemini out (quota/outage): other free providers, then local model
        for name, url, key_env, model in FREE_PROVIDERS:
            if not os.environ.get(key_env) or (name, model) in _DEAD_P:
                continue
            for attempt in range(2):            # free tiers rate-limit per minute: wait once, then rotate to the next provider
                try:
                    _o = ask_openai_compat(prompt, schema, name, url, os.environ[key_env], model)
                    _quota("ok", name)
                    return _o
                except Exception as e:  # noqa: BLE001
                    last = f"{last}; {name} failed: {str(e)[:100]}"
                    _quota("429" if "429" in str(e) else "fail", name)
                    print(f"  {name} {model} failed: {str(e)[:160]}", file=sys.stderr)
                    if "429" in str(e) and attempt == 0 and time.time() - _T0 < BUDGET_S - 60:
                        time.sleep(15)
                        continue
                    if attempt == 0 and ("validate JSON" in str(e) or "JSON" in type(e).__name__):   # model emitted bad JSON: one more try
                        continue
                    if re.search(r"429|timed out|HTTP (401|402|403|404|410|413|5\d\d)", str(e)):
                        _DEAD_P[(name, model)] = time.time()   # skip it for the rest of this run
                    break
        try:
            return ask_local(prompt, schema)
        except Exception as e:  # noqa: BLE001
            last = f"{last}; local fallback failed: {e}"
    try:                                        # health.py turns this into a needs-you issue when every tier is out
        (Path(__file__).resolve().parent.parent / "state" / "llm_exhausted.json").write_text(
            json.dumps({"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "why": str(last)[:300]}))
    except OSError:
        pass
    if os.environ.get("LLM_SOFT_FAIL") == "1":      # scheduled workflows: quota-only trouble ends 'success', no failure email (health.py still sees llm_exhausted.json)
        print(f"skipped: every free LLM tier is out of quota/unavailable ({str(last)[:200]})", file=sys.stderr)
        raise SystemExit(0)
    raise SystemExit(f"Gemini failed: {last}")


def _json_schema(s):
    """Gemini-style schema (type: OBJECT/STRING...) -> standard JSON schema for Ollama."""
    if isinstance(s, dict):
        out = {k: _json_schema(v) for k, v in s.items()}
        if isinstance(out.get("type"), str):
            out["type"] = out["type"].lower()
        return out
    if isinstance(s, list):
        return [_json_schema(x) for x in s]
    return s


# Free OpenAI-compatible APIs, tried in order after Gemini when their key is in .env / GitHub Secrets.
# Add a line + a key to add a provider. Models change often: override with env <KEY>_MODEL if one is retired.
FREE_PROVIDERS = [
    ("groq", "https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY",
     os.environ.get("GROQ_API_KEY_MODEL", "openai/gpt-oss-120b")),
    ("groq", "https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", "qwen/qwen3.8-27b"),
    ("groq", "https://api.groq.com/openai/v1/chat/completions", "GROQ_API_KEY", "openai/gpt-oss-20b"),   # own rate bucket (listed 2026-12-04); gpt-oss sometimes emits invalid JSON
    ("cerebras", "https://api.cerebras.ai/v1/chat/completions", "CEREBRAS_API_KEY",
     os.environ.get("CEREBRAS_API_KEY_MODEL", "llama-3.3-70b")),
    ("openrouter", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY",
     os.environ.get("OPENROUTER_API_KEY_MODEL", "google/gemma-4-31b-it:free")),
    ("openrouter", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY",
     "nvidia/nemotron-3-ultra-550b-a55b:free"),
    ("nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", os.environ.get("NVIDIA_API_KEY_MODEL", "moonshotai/kimi-k3.1-pro")),
    ("nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", "nvidia/nemotron-3-ultra-550b-a55b"),
    ("nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", "z-ai/glm-5.3-flash"),
    ("nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", "nvidia/nemotron-3.5-lightning-30b-a3b"),   # NIM free tier ~40 req/min
    ("mistral", "https://api.mistral.ai/v1/chat/completions", "MISTRAL_API_KEY", os.environ.get("MISTRAL_API_KEY_MODEL", "mistral-small-latest")),
    ("mistral", "https://api.mistral.ai/v1/chat/completions", "MISTRAL_API_KEY", "mistral-large-latest"),
    # GitHub Models: free with the workflow's GITHUB_TOKEN (needs `permissions: models: read`), last cloud tier
    ("github", "https://models.github.ai/inference/chat/completions", "GITHUB_TOKEN",
     os.environ.get("GITHUB_MODELS_MODEL", "openai/gpt-4.1-mini")),          # free model ids change often: list them with curl https://openrouter.ai/api/v1/models
]


def ask_openai_compat(prompt, schema, name, url, key, model, timeout=60):
    """Any OpenAI-style chat API in JSON mode. The schema goes into the prompt (these APIs ignore Gemini schemas)."""
    import urllib.error
    import urllib.request
    body = json.dumps({"model": model, "temperature": 0.4, "response_format": {"type": "json_object"},
                       "messages": [{"role": "user", "content": prompt + "\n\nReply with ONLY a JSON object matching this schema:\n"
                                     + json.dumps(_json_schema(schema))}]}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": "clip-autopilot/1.0",
                                                         "Authorization": f"Bearer {key}"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            out = json.loads(json.loads(r.read())["choices"][0]["message"]["content"])
    except urllib.error.HTTPError as e:                  # the body says why (too large / bad JSON / limit)
        raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}") from None
    print(f"  used {name} {model}", file=sys.stderr)
    return out


def ask_omniroute(prompt, schema):
    """OmniRoute gateway (OpenAI-compatible). Key: env OMNIROUTE_API_KEY or ~/.omniroute_key (never printed). None = tier unavailable."""
    key = os.environ.get("OMNIROUTE_API_KEY")
    if not key:
        kf = os.path.expanduser("~/.omniroute_key")
        key = open(kf).read().strip() if os.path.exists(kf) else ""
    if not key:
        return None
    base = os.environ.get("OMNIROUTE_URL", "http://localhost:20128/v1").rstrip("/")
    return ask_openai_compat(prompt, schema, "omniroute", base + "/chat/completions", key,
                             os.environ.get("OMNIROUTE_MODEL", "auto"))


def ask_via(prompt, schema, tier, model=None):
    """One specific tier/model (used by best-of-N so candidates come from different models). tier = 'omniroute' or a FREE_PROVIDERS name."""
    if tier == "omniroute":
        os.environ["OMNIROUTE_MODEL"] = model or "auto"
        out = ask_omniroute(prompt, schema)
        if out is None:
            raise RuntimeError("omniroute unavailable")
        return out
    for name, url, key_env, m in FREE_PROVIDERS:
        if name == tier and os.environ.get(key_env) and (model is None or model == m):
            return ask_openai_compat(prompt, schema, name, url, os.environ[key_env], m, timeout=150)   # explicit best-of/code generation: big models need minutes
    raise RuntimeError(f"tier {tier}/{model} not configured")


JUDGE_SCHEMA = {"type": "OBJECT", "properties": {"best": {"type": "INTEGER"}, "why": {"type": "STRING"}}, "required": ["best", "why"]}


def routes():
    """Three different models for best-of-3. Mac: OmniRoute code/chat models; cloud: distinct free providers that have a key."""
    if os.environ.get("OMNIROUTE_API_KEY") or os.path.exists(os.path.expanduser("~/.omniroute_key")):
        return [("omniroute", "cfp/moonshotai/kimi-k2.7-code"), ("omniroute", "cfp/zai-org/glm-5.2"), ("omniroute", "auto/deepseek")]
    seen, out = set(), []
    for name, _u, key_env, m in FREE_PROVIDERS:
        if os.environ.get(key_env) and name not in seen and (name, m) not in _DEAD_P:
            seen.add(name); out.append((name, m))
    return out[:3]


def best_of(client, prompt, schema, what, valid=lambda r: True, n=3, only_if=True):
    """Best-of-N from different models, judged by yet another model (Gemini / omniroute auto/gemini).
    Falls back to the normal single ask() when fewer than 2 candidates work or the LLM time budget is mostly spent."""
    if not only_if or os.environ.get("BEST_OF", "1") == "0" or time.time() - _T0 > BUDGET_S * 0.6:
        return ask(client, prompt, schema)
    cands = []
    for tier, model in routes()[:n]:
        if time.time() - _T0 > BUDGET_S * 0.7:
            break
        ck = _cache_key(f"{tier}/{model}|{prompt}", schema)
        r = _cache_get(ck)
        if r is None:
            try:
                r = ask_via(prompt, schema, tier, model)
            except (Exception, SystemExit) as e:  # noqa: BLE001 - one model down must not stop the others
                print(f"  best-of {tier}/{model}: {str(e)[:80]}", file=sys.stderr)
                if "429" in str(e) or "timed out" in str(e):
                    _DEAD_P[(tier, model)] = time.time()
                continue
            _cache_put(ck, r)
        if valid(r):
            cands.append((f"{tier}/{model}", r))
    if len(cands) < 2:
        return cands[0][1] if cands else ask(client, prompt, schema)
    listing = "\n".join(f"### CANDIDATE {i}\n{json.dumps(r)[:3500]}" for i, (_m, r) in enumerate(cands))
    try:
        os.environ["OMNIROUTE_MODEL"] = "auto/gemini"       # judge from a different family than the authors where possible
        j = ask(client, f"You are a strict judge. Task that was given to {len(cands)} writers: {what}.\n\nTASK PROMPT (abridged):\n"
                        f"{prompt[:2500]}\n\n{listing}\n\nPick the candidate that is most faithful to the transcript, most "
                        f"scroll-stopping and valid. Reply best = its number.", JUDGE_SCHEMA)
        k = int(j.get("best", 0))
        k = k if 0 <= k < len(cands) else 0
        print(f"  best-of: {what}: picked {cands[k][0]} of {[m for m, _ in cands]} ({str(j.get('why'))[:80]})", file=sys.stderr)
        return cands[k][1]
    except (Exception, SystemExit) as e:  # noqa: BLE001 - judge down: first candidate
        print(f"  best-of judge failed ({str(e)[:60]}), using {cands[0][0]}", file=sys.stderr)
        return cands[0][1]
    finally:
        os.environ["OMNIROUTE_MODEL"] = "auto"


def ask_local(prompt, schema, model=os.environ.get("LOCAL_MODEL", "qwen3:8b")):
    """Ollama on this Mac (http://127.0.0.1:11434). Only reached when every Gemini model failed."""
    import urllib.request
    body = json.dumps({"model": model, "stream": False, "format": _json_schema(schema),
                       "options": {"temperature": 0.4, "num_ctx": 16384},
                       "messages": [{"role": "user", "content": prompt + "\n/no_think"}]}).encode()
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=body,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=900) as r:
        msg = json.loads(r.read())["message"]["content"]
    print(f"  used local model {model}", file=sys.stderr)
    return json.loads(msg)


def fmt(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def merge_fragments(words):
    """Whisper splits numbers like "$80" ",000" or "3" "%": glue them back into one caption word."""
    out = []
    for w in words:
        if out and re.match(r"^[,.]?\d|^%|^,\d", w["w"]) and re.search(r"\d$", out[-1]["w"]) \
                and w["s"] - out[-1]["e"] < 0.3 and re.match(r"^[,.%]", w["w"]):
            out[-1] = {**out[-1], "w": out[-1]["w"] + w["w"], "e": w["e"]}
        else:
            out.append(dict(w))
    return out


END = re.compile(r"[.?!][\"')\]]*$")


def snap(words, start, end, payoff_at):
    """Start on a sentence start (back up to 6s, else forward); end at the end of the payoff sentence."""
    idx = [i for i, w in enumerate(words) if start - 0.3 <= w["s"] <= end + 0.3]
    if not idx:
        return None
    i0, i1 = idx[0], idx[-1]
    if i0 > 0 and not END.search(words[i0 - 1]["w"]):
        back = next((j for j in range(i0 - 1, -1, -1)
                     if END.search(words[j]["w"]) or words[i0]["s"] - words[j]["s"] > 6), None)
        if back is not None and END.search(words[back]["w"]) and words[i0]["s"] - words[back + 1]["s"] <= 6:
            i0 = back + 1
        else:
            fwd = next((j for j in range(i0, i1) if END.search(words[j]["w"])), None)
            if fwd is not None and words[fwd + 1]["s"] - words[i0]["s"] <= 6:
                i0 = fwd + 1
    # end: finish the sentence that contains the payoff, unless the clip would get too short
    pay = next((j for j in range(i0, len(words)) if words[j]["s"] >= payoff_at - 0.2), i1)
    stop = next((j for j in range(pay, min(len(words), pay + 60)) if END.search(words[j]["w"])), None)
    if stop is not None and words[stop]["e"] - words[i0]["s"] >= 15:
        i1 = stop
    elif not END.search(words[i1]["w"]):
        nxt = next((j for j in range(i1, min(len(words), i1 + 25)) if END.search(words[j]["w"])), i1)
        i1 = nxt
    return words[i0: i1 + 1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript"); ap.add_argument("rules"); ap.add_argument("out")
    ap.add_argument("--exclude", nargs="*", default=[], help="ranges in minutes, e.g. 16.3-17.45")
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--reuse-raw", action="store_true", help="reuse OUT.raw.json candidates instead of asking again")
    ap.add_argument("--no-critic", action="store_true", help="skip the hook critic pass (hook_critic.py)")
    ap.add_argument("--critic-rounds", type=int, default=3)
    a = ap.parse_args()

    tr = json.load(open(a.transcript))
    rules = yaml.safe_load(open(a.rules))
    excl = [tuple(float(x) * 60 for x in r.split("-")) for r in a.exclude]
    words = merge_fragments([w for s in tr["segments"] for w in s["words"]
                             if not any(lo <= w["s"] <= hi for lo, hi in excl)])
    segs = [s for s in tr["segments"] if not any(lo <= s["start"] <= hi for lo, hi in excl)]
    lines = "\n".join(f"[{fmt(s['start'])}-{fmt(s['end'])}] {s['text']}" for s in segs)
    clip = rules["clip"]

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    moment_schema = {
        "type": "OBJECT",
        "properties": {"moments": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
            "start": {"type": "NUMBER"}, "end": {"type": "NUMBER"},
            "hook_start": {"type": "NUMBER"}, "hook_end": {"type": "NUMBER"},
            "hook_line": {"type": "STRING"},
            "payoff_at": {"type": "NUMBER"}, "payoff_line": {"type": "STRING"},
            "speaker_is_guest": {"type": "BOOLEAN"},
            "hook_style": {"type": "STRING", "enum": ["cold_open", "bold_line", "open_loop"]},
            "hook_texts": {"type": "ARRAY", "items": {"type": "STRING"}},
            "title": {"type": "STRING"},
            "scores": {"type": "OBJECT", "properties": {
                "hook": {"type": "INTEGER"}, "complete_point": {"type": "INTEGER"}, "energy": {"type": "INTEGER"},
                "quotable": {"type": "INTEGER"}, "surprise": {"type": "INTEGER"}}},
            "why": {"type": "STRING"}},
            "required": ["start", "end", "hook_start", "hook_end", "hook_line", "payoff_at", "payoff_line",
                         "speaker_is_guest", "hook_style", "hook_texts", "title", "scores", "why"]}}},
        "required": ["moments"]}

    lf = os.path.join(ROOT, "state", "learnings.md")
    learned = open(lf).read()[:3000] if os.path.exists(lf) else "(no results yet)"
    rf = os.path.join(ROOT, "state", "review_rules.md")             # scripts/review3.py: visual lessons from weak vs strong reels
    learned += ("\n" + open(rf).read()[:800]) if os.path.exists(rf) else ""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ref_learn
        learned += "\n" + ref_learn.read(["hook", "psychology", "script"], 1200)     # owner's reference reels (scripts/ref_intake.py)
    except Exception:  # noqa: BLE001
        pass
    hooks_cfg = yaml.safe_load(open(os.path.join(ROOT, "config", "hooks.yaml")))
    style_w = hooks_cfg.get("style_weights", {})
    cr = rules.get("creator") or {}
    who = cr.get("name") or rules.get("campaign", {}).get("name", "the creator")
    about = cr.get("about", "")
    banned = "; ".join(clip.get("banned_styles", []) or [])
    audience = (rules.get("audience") or {}).get("target", "US viewers")
    def mkprompt(lines, nn):
      return f"""You are a short-form editor clipping long-form content for the creator's official clipping campaign.
Creator (the person we promote): {who}. {about}
PREFER moments with a PUNCHLINE or CONFLICT (a surprising reveal, an objection/pushback, a number that shocks, a deal turning) over calm explanation; the clip must END on the payoff; never alter or reorder the speech (original audio is used as is).
Campaign: {rules.get("campaign", {}).get("name", "")}. Banned: {banned or "misleading edits, fake quotes"}.
Never hurt the creator's reputation. Audience: {audience}.

Find the {nn} best standalone clips ({clip['min_seconds']}-60 seconds, ideally 18-35s: our 38 s clips kept only 4-21% of viewers, shorter ones hold better; end on a punchline or an opinion that invites a reply) where {who.upper()} is
speaking (skip other speakers' monologues). They must not overlap. Score each 1-10 on: hook strength of its single strongest line, complete
point/story, energy, quotable line, surprise (without being misleading).
For each clip (ALL times as total seconds from the start, e.g. 12:30.50 -> 750.5):
- start/end: start at a sentence start, end right after the payoff (no trailing filler).
- hook_line: the single strongest sentence INSIDE the clip, with hook_start/hook_end (2-5s long).
- payoff_at: the time the hook/question is answered inside the clip, and payoff_line.
- hook_style: the best fit for this clip. cold_open only if the hook line is at least 8s after start;
  open_loop only if the payoff is in the last 30%; otherwise bold_line. Try to give a mix of all three.
- hook_texts: 3 different on-screen hook texts, 5-10 words each, that only restate what is actually said
  (no invented numbers, claims, promises or generalisations beyond the speaker's words). Plain words, no emojis.
- title: short post caption (campaign style, e.g. "Most people will ignore this advice.").
Return them best first.
HOOK FORMULAS (write each hook text with ONE of these ids in mind): {formulas_text()}
DOPAMINE LOOP (storytelling): prefer moments that run stakes -> big question -> head fake -> payoff; hooks should open the stakes or the question, never give the payoff away.

WHAT OUR PAST CLIPS TAUGHT US (follow these when they apply):
{learned}

TRANSCRIPT (timestamps m:ss.ss):
{lines}"""
    if a.reuse_raw and os.path.exists(a.out + ".raw.json"):
        moments = json.load(open(a.out + ".raw.json"))
    else:
        print("asking Gemini for moments...", file=sys.stderr)
        # long transcripts: ask per ~8k-token chunk (free models choke / 429 on huge prompts), merge, keep order by chunk
        seglines = lines.split("\n")
        chunks, cur, size = [], [], 0
        for ln in seglines:
            if size + len(ln) > CHUNK_CHARS and cur:
                chunks.append("\n".join(cur)); cur, size = [], 0
            cur.append(ln); size += len(ln) + 1
        if cur:
            chunks.append("\n".join(cur))
        per = max(2, -(-a.n * 2 // len(chunks)) + (1 if len(chunks) > 1 else 0))
        moments = []
        for ci, ch in enumerate(chunks):
            print(f"asking for moments, chunk {ci + 1}/{len(chunks)}...", file=sys.stderr)
            try:
                moments += ask(client, mkprompt(ch, per), moment_schema)["moments"]
            except SystemExit as e:                 # budget/LLM out: keep what earlier chunks gave
                if not moments:
                    raise
                print(f"  stopping early: {e}", file=sys.stderr); break
        moments.sort(key=lambda m: -sum((m.get("scores") or {}).values()))
        moments = moments[: a.n * 2]
        json.dump(moments, open(a.out + ".raw.json", "w"), indent=1)

    out = []
    for i, m in enumerate(moments):
        cw = snap(words, m["start"], m["end"], m["payoff_at"])
        if not cw:
            continue
        m["start"], m["end"] = cw[0]["s"], cw[-1]["e"]
        m["hook_start"] = max(m["hook_start"], m["start"])
        # truth check + spelling fix + key words, in one call
        check_schema = {"type": "OBJECT", "properties": {
            "hook_checks": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
                "text": {"type": "STRING"}, "faithful": {"type": "BOOLEAN"}, "strength": {"type": "INTEGER"},
                "reason": {"type": "STRING"}}}},
            "words": {"type": "ARRAY", "items": {"type": "STRING"}},
            "key_word_indices": {"type": "ARRAY", "items": {"type": "INTEGER"}},
            "misleading_risk": {"type": "STRING"},
            "changes": {"type": "ARRAY", "items": {"type": "STRING"}}},
            "required": ["hook_checks", "words", "key_word_indices", "misleading_risk", "changes"]}
        wl = [w["w"] for w in cw]
        cprompt = f"""Clip transcript (word list, {len(wl)} words): {json.dumps(wl)}

1. For each hook text below, say if it is FAITHFUL to what is said in this clip (no overstatement, no invented
   facts), and rate its scroll-stopping strength 1-10: {json.dumps(m['hook_texts'])}
2. Return "words": the SAME {len(wl)} words in the same order, with spelling, capitalisation and punctuation
   fixed for on-screen captions. The speech recogniser often mishears NAMES: correct any misheard name of a
   well-known person, company or product to its real spelling (e.g. a famous entrepreneur's surname), and
   and these names: {json.dumps(cr.get("names", []))}. Write money as digits ($80,000); when the unit is clear from context
   (e.g. revenue in millions) write it so a viewer reads it right ($3M). Never merge, split, add or drop words.
   Fillers like "um"/"uh" stay as they are (the editor removes them).
   Also list every word you changed in "changes" as "old -> new".
3. key_word_indices: up to 8 indices of words worth highlighting (numbers, money, strong verbs, key nouns).
4. misleading_risk: "none" or a one-line note if this clip could be read out of context."""
        for _ in range(3):                 # free fallback models sometimes drop a key: ask again, then default
            chk = ask(client, cprompt, check_schema)
            if all(k in chk for k in ("hook_checks", "key_word_indices", "misleading_risk")):
                break
        chk.setdefault("hook_checks", []); chk.setdefault("key_word_indices", []); chk.setdefault("misleading_risk", "unknown")
        if len(chk.get("words") or []) == len(wl):
            fixed = chk["words"]
        else:                       # apply the listed corrections in order instead
            fixed, pos = list(wl), 0
            for c in chk.get("changes", []):
                if "->" not in c:
                    continue
                old, new = (x.strip() for x in c.split("->", 1))
                j = next((k for k in range(pos, len(fixed)) if fixed[k] == old), None)
                if j is not None and new and " " not in new:
                    fixed[j], pos = new, j + 1
            chk["words"] = fixed
        for k in range(1, len(fixed)):          # "$3M million" -> "$3 million" (and "$1M to" before it)
            if re.match(r"(?i)million", fixed[k]) and re.match(r"^\$\d+M$", fixed[k - 1]):
                for j in range(max(0, k - 4), k):
                    if re.match(r"^\$\d+M$", fixed[j]):
                        fixed[j] = fixed[j][:-1]
        # end on the payoff line if it is inside the clip
        tail = [clean_w(x) for x in m["payoff_line"].split()][-3:]
        cwn = [clean_w(w["w"]) for w in cw]
        hit = next((k + len(tail) - 1 for k in range(len(cwn) - len(tail), -1, -1) if cwn[k:k + len(tail)] == tail), None)
        if hit is not None and cw[hit]["e"] - cw[0]["s"] >= 15 and hit < len(cw) - 1:
            cw, fixed = cw[: hit + 1], fixed[: hit + 1]
            m["end"] = cw[-1]["e"]
            chk["key_word_indices"] = [k for k in chk["key_word_indices"] if k <= hit]
        good = [h for h in chk["hook_checks"] if h.get("faithful")]
        if not good:
            print(f"  clip {i+1}: no faithful hook text, skipped: "
                  + "; ".join(f"{h['text']} -> {h['reason']}" for h in chk["hook_checks"]), file=sys.stderr)
            continue
        best = max(good, key=lambda h: h.get("strength", 0))
        m.update({
            "hook_text": best["text"], "hook_checks": chk["hook_checks"],
            "misleading_risk": chk["misleading_risk"], "spelling_changes": chk.get("changes", []),
            "words": [{"w": f, "s": w["s"], "e": w["e"], "p": w["p"]} for f, w in zip(fixed, cw)],
            "key_words": [k for k in chk["key_word_indices"] if 0 <= k < len(cw)],
            "spelling_fixed": True,
        })
        if not (m["start"] <= m["payoff_at"] <= m["end"] + 0.5):
            m["payoff_warning"] = "payoff outside clip"
        out.append(m)
        print(f"candidate {i+1}: {fmt(m['start'])}-{fmt(m['end'])} ({m['end']-m['start']:.0f}s) {m['hook_style']}: "
              f"\"{m['hook_text']}\"", file=sys.stderr)
        if len(out) >= a.n * 2:
            break

    out = [m for m in out if "payoff_warning" not in m and 12 <= m["end"] - m["start"] <= 75]
    if not a.no_critic:                             # sceptical-viewer pass: rewrite weak hooks, drop the rest
        from hook_critic import critique
        for m in out:
            if time.time() - _T0 > BUDGET_S * 0.8:      # out of time: skip the rest (they drop out unless nothing passes); a slow free model must not kill the run
                m["critic"] = {"pass": False, "total": 0, "skipped": True}
                continue
            print(f"critic: {fmt(m['start'])} \"{m['hook_text']}\"", file=sys.stderr)
            try:
                critique(client, m, a.critic_rounds, log=lambda s: print(s, file=sys.stderr))
            except Exception as e:  # noqa: BLE001
                print(f"  critic failed: {str(e)[:150]}", file=sys.stderr)
                m["critic"] = m.get("critic") or {"pass": False, "total": 0, "skipped": True}
        passing = [m for m in out if m["critic"]["pass"]]
        if len(passing) < len(out):
            print(f"critic dropped {len(out) - len(passing)} weak clip(s)", file=sys.stderr)
        if not passing:                             # never return nothing: keep the best, flagged for review
            passing = sorted(out, key=lambda m: m["critic"]["total"], reverse=True)[:1]
            for m in passing:
                m["critic"]["warning"] = "no clip passed the critic; best one kept for manual review"
        out = passing

    # keep the best n, preferring a different hook style for each (spec: 3 samples, 3 styles)
    def total(m):
        base = sum(m["scores"].values()) + (m["critic"]["total"] / 3 if "critic" in m else 0)
        return base * float(style_w.get(m["hook_style"], 1.0))   # learned from results (scripts/learn.py)
    out.sort(key=total, reverse=True)
    picked, styles = [], set()
    for m in out:
        if m["hook_style"] not in styles:
            picked.append(m); styles.add(m["hook_style"])
    for m in out:                                   # fill up if a style had no candidate
        if len(picked) >= a.n:
            break
        if m not in picked:
            picked.append(m)
    picked = picked[: a.n]
    missing = [s for s in ("cold_open", "bold_line", "open_loop") if s not in {m["hook_style"] for m in picked}]
    for m in picked:                                # re-assign a duplicate style if the clip allows it
        if missing and sum(1 for x in picked if x["hook_style"] == m["hook_style"]) > 1:
            s = missing[0]
            rel_hook = m["hook_start"] - m["start"]
            rel_pay = (m["payoff_at"] - m["start"]) / max(m["end"] - m["start"], 1)
            if (s == "cold_open" and rel_hook >= 8) or (s == "open_loop" and rel_pay >= 0.7) or s == "bold_line":
                m["hook_style"] = missing.pop(0)
    for m in picked:
        print(f"PICKED {fmt(m['start'])}-{fmt(m['end'])} {m['hook_style']} score {total(m)}: \"{m['hook_text']}\"",
              file=sys.stderr)
    json.dump(picked, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
