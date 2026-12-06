"""Find an OmniRoute model that answers right now and save its id to ~/.claude_free_model (read by ~/bin/claude-free when FREE_MODEL is unset).
Key is read in-process from ~/.omniroute_key and never printed. Prints the chosen id or 'none'."""
import json, os, sys, urllib.request

BASE = "http://127.0.0.1:20128/v1"
KEY = open(os.path.expanduser("~/.omniroute_key")).read().strip()


def call(path, body=None, timeout=40):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {KEY}", "content-type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=timeout))


ids = [m["id"] for m in call("/models").get("data", [])]
pref = [i for i in ids if i.startswith("auto")] + [i for i in ids if any(k in i for k in ("kimi", "qwen", "glm", "gpt-oss", "llama", "deepseek", "gemini"))]
if len(sys.argv) > 1 and sys.argv[1] == "list":
    print(len(ids), "models;", ", ".join(pref[:40])); sys.exit(0)
cands = [i for i in ids if i.startswith(("cfp/", "ddgw/", "mmcode/", "auto/best", "auto/coding", "auto/fast", "auto/chat", "auto/kimi", "auto/qwen", "auto/glm", "auto/llama", "auto/gemini", "auto/deepseek"))]
for m in dict.fromkeys(cands):     # Claude Code streams over /v1/messages: a model only counts if its stream ends with message_stop
    try:
        req = urllib.request.Request("http://127.0.0.1:20128/v1/messages", data=json.dumps({"model": m, "max_tokens": 16, "stream": True, "messages": [{"role": "user", "content": "say ok"}]}).encode(),
                                     headers={"x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"})
        body = urllib.request.urlopen(req, timeout=45).read().decode()
        if "message_stop" in body and "text_delta" in body:
            open(os.path.expanduser("~/.claude_free_model"), "w").write(m); print(m); sys.exit(0)
        print(f"  {m}: no message_stop", file=sys.stderr)
    except Exception as e:  # noqa: BLE001
        print(f"  {m}: {str(e)[:60]}", file=sys.stderr)
print("none"); sys.exit(1)
