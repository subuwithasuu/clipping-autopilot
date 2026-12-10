"""SCRIPT score (1-10) for a growth-reel script, free LLM chain (pick_moments.ask). Dimensions: hook (first 2 s), open_loop, specificity, payoff, originality (vs the style bible's
viral-script structures) judged by the model; pacing computed (4-8 words per spoken line = 10, drifting away costs 2 per word). total = mean of the 6. Log: state/script_scores.json."""
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "state" / "script_scores.json"
DIMS = ("hook", "open_loop", "rehook", "specificity", "payoff", "loopback", "originality")
SCHEMA = {"type": "OBJECT", "properties": {**{d: {"type": "NUMBER"} for d in DIMS}, "weakest_fix": {"type": "STRING"}}, "required": [*DIMS, "weakest_fix"]}
THRESHOLD = 8.0


def pacing(lines: list[str]) -> float:
    pen = sum(max(0, 4 - n, n - 8) for n in (len(re.findall(r"\S+", l)) for l in lines))
    return round(max(1.0, 10 - 2 * pen / max(len(lines), 1)), 1)


def score(client, sc: dict, tag: str = "") -> dict:
    from pick_moments import ask
    try:
        bible = "\n".join("- " + r for r in json.loads((ROOT / "state" / "style_bible.json").read_text()).get("rules", [])[:6])
    except Exception:  # noqa: BLE001
        bible = "none"
    j = ask(client, f"""You are a strict viral short-video script editor. Score this faceless Reel script 1-10 per dimension (10 = as good as the best viral Shorts; 5 = generic AI content; be harsh):
hook = does hook_text + the first spoken line create a specific, surprising, high-stakes pull in the first 2 seconds (no "Did you know", no generic claim);
open_loop = is a question or tension opened early and held until the payoff;
rehook = a new question/contrast/number every ~2 lines so attention never drops for 4 s;
loopback = the last line answers the hook AND flows grammatically into the first word of hook_text for a seamless replay;
specificity = one concrete name/number/example the viewer can picture, no filler or jargon;
payoff = does the end deliver a satisfying, memorable insight and loop back to the hook;
originality = a fresh angle versus common content on this topic, following these proven viral structures:
{bible}
JSON: {{"hook":n,"open_loop":n,"rehook":n,"specificity":n,"payoff":n,"loopback":n,"originality":n,"weakest_fix":"one concrete rewrite instruction for the weakest dimension, about the SCRIPT WORDS only (not visuals, colours or camera)"}}
SCRIPT: {json.dumps({k: sc.get(k) for k in ("hook_text", "lines")})}""", SCHEMA)
    s = {d: float(j[d]) for d in DIMS}
    s["pacing"] = pacing(sc["lines"])
    out = {"at": datetime.now(timezone.utc).isoformat(timespec="minutes"), "tag": tag, "hook_text": sc["hook_text"], **s, "total": round(sum(v for k, v in s.items() if k != "loopback") / max(len(s) - 1, 1), 2), "fix": j.get("weakest_fix", "")}
    try:
        log = json.loads(LOG.read_text()) if LOG.exists() else []
        LOG.write_text(json.dumps((log + [out])[-300:], indent=1))
    except Exception:  # noqa: BLE001
        pass
    return out
