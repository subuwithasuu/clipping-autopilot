"""Free vision-language model call (never Claude): OpenRouter free gemma-4 -> GitHub Models gpt-4.1-mini (GITHUB_TOKEN) -> Gemini (free key).
  ask_vision(prompt, [jpg/png paths]) -> str.  Raises RuntimeError when every tier fails (callers must treat that as "unscored", not "bad")."""
from __future__ import annotations

import base64
import json
import os
import urllib.request
from pathlib import Path

_k = Path.home() / ".omniroute_key"
if not os.environ.get("OMNIROUTE_API_KEY") and _k.exists():
    os.environ["OMNIROUTE_API_KEY"] = _k.read_text().strip()
TIERS = ([("omniroute", os.environ.get("OMNIROUTE_URL", "http://127.0.0.1:20128/v1").rstrip("/") + "/chat/completions", "OMNIROUTE_API_KEY",
           os.environ.get("OMNIROUTE_JUDGE", "auto/gemini"))] if os.path.exists(os.path.expanduser("~/.omniroute_key")) else []) + [
    ("nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", "nvidia/nemotron-3.5-super-vl-120b-a12b"),
    ("nvidia", "https://integrate.api.nvidia.com/v1/chat/completions", "NVIDIA_API_KEY", "google/gemma-3-12b-it"),
    ("openrouter", "https://openrouter.ai/api/v1/chat/completions", "OPENROUTER_API_KEY", os.environ.get("VISION_MODEL", "google/gemma-4-31b-it:free")),
    ("github", "https://models.github.ai/inference/chat/completions", "GITHUB_TOKEN", "openai/gpt-4.1-mini"),
]


def _b64(p) -> tuple[str, str]:
    p = Path(p)
    return base64.b64encode(p.read_bytes()).decode(), "png" if p.suffix == ".png" else "jpeg"


def ask_vision(prompt: str, images: list, max_tokens: int = 700) -> str:
    imgs = [_b64(p) for p in images]
    content = [{"type": "text", "text": prompt}] + [{"type": "image_url", "image_url": {"url": f"data:image/{t};base64,{b}"}} for b, t in imgs]
    errs = []
    for name, url, env, model in TIERS:
        key = os.environ.get(env)
        if not key:
            continue
        body = json.dumps({"model": model, "temperature": 0.2, "max_tokens": max_tokens, "messages": [{"role": "user", "content": content}]}).encode()
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json", "User-Agent": "clip-autopilot/1.0", "Authorization": f"Bearer {key}"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read())["choices"][0]["message"]["content"].strip()
        except Exception as e:  # noqa: BLE001
            errs.append(f"{name}: {str(e)[:80]}")
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        try:
            from google import genai
            from google.genai import types
            c = genai.Client(api_key=key)
            parts = [types.Part.from_bytes(data=Path(p).read_bytes(), mime_type=f"image/{_b64(p)[1]}") for p in images]
            return c.models.generate_content(model="gemini-3.5-flash-lite", contents=[prompt, *parts]).text.strip()
        except Exception as e:  # noqa: BLE001
            errs.append(f"gemini: {str(e)[:80]}")
    raise RuntimeError("no vision model: " + "; ".join(errs))


def ask_vision_json(prompt: str, images: list, max_tokens: int = 700) -> dict:
    import re
    err = None
    for k in range(3):                   # malformed/truncated JSON from a free tier: retry with more room and a "compact" reminder
        txt = ask_vision(prompt + "\nReply with ONLY one valid compact JSON object, no prose, no trailing commas." + (" Keep every value under 12 words." if k else ""), images, max_tokens * (k + 1))
        m = re.search(r"\{.*\}", txt, re.S)
        try:
            if not m:
                raise ValueError("vision reply had no JSON")
            return json.loads(m.group(0))
        except ValueError as e:
            err = e
    raise RuntimeError(f"vision JSON failed 3x: {err}")
