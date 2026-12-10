"""Style mixer: re-colour a custom beat with a recipe from state/styles/*.json.
Beat hex colours are ranked by use; the most-used dark/light one becomes bg/text, the most saturated one accent.
Usage: styles.py list | styles.py apply <beat_slug> <recipe_id|random> [out.json]"""
import colorsys, json, random, re, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")


def recipes() -> dict:
    return {p.stem: json.loads(p.read_text()) for p in sorted((ROOT / "state/styles").glob("*.json"))}


def _hsl(h):
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return colorsys.rgb_to_hls(r, g, b)  # h, l, s


def apply_recipe(beat: dict, rec: dict) -> dict:
    blob = beat["css"] + beat["js"]
    cnt = Counter(c.lower() for c in HEX.findall(blob))
    if not cnt:
        return beat
    cols = list(cnt)
    dk = min(cols, key=lambda c: _hsl(c)[1])
    bg = dk if _hsl(dk)[1] < .3 else cnt.most_common(1)[0][0]
    rest = [c for c in cols if c != bg]
    accent = max(rest, key=lambda c: _hsl(c)[2] * cnt[c], default=None)
    rest = [c for c in rest if c != accent]
    text = max(rest, key=lambda c: _hsl(c)[1], default=None)
    m = {bg: rec["colors"]["bg"]}
    if accent: m[accent] = rec["colors"]["accent"]
    if text: m[text] = rec["colors"]["text"]
    ex = rec["colors"].get("extra") or [rec["colors"]["accent"]]
    for i, c in enumerate(c for c in rest if c != text):
        m[c] = ex[i % len(ex)]
    sub = lambda s: HEX.sub(lambda x: m.get(x.group(0).lower(), x.group(0)), s)
    out = dict(beat, css=sub(beat["css"]), js=sub(beat["js"]))
    out["slug"] = f"{beat['slug']}__{rec['id']}"
    out["style"] = rec["id"]
    return out


def _l(x) -> list:
    return x if isinstance(x, list) else ([x] if isinstance(x, str) and x else [])     # outlier recipes sometimes carry a string where a list is expected


def mix(ids: list[str]) -> Path:
    """House style from 2-3 recipes: bg from the 1st, accent from the 2nd, text from the 3rd (or 1st), heading font from the 1st, body font from the 2nd,
    easing/signature/extra colours merged. Saved as state/styles/house-<ids>.json so the A/B picker treats it like any recipe."""
    r = recipes()
    a, b, c = (r[i] for i in (ids + [ids[0]])[:3])
    rec = {"id": "house-" + "-".join(i.replace("ref-", "")[:6] for i in ids), "name": "House: " + " + ".join(r[i]["name"] for i in ids),
           "colors": {"bg": a["colors"]["bg"], "accent": b["colors"]["accent"], "text": c["colors"]["text"],
                      "extra": list(dict.fromkeys(sum((_l(r[i]["colors"].get("extra")) for i in ids), [])))[:3]},
           "fonts": {"head": a["fonts"].get("head", ""), "body": b["fonts"].get("body", "")},
           "easing": list(dict.fromkeys(sum((_l(r[i].get("easing")) for i in ids), [])))[:4], "pace": a.get("pace", ""),
           "caption_style": b.get("caption_style", ""), "signature": list(dict.fromkeys(sum((_l(r[i].get("signature")) for i in ids), [])))[:5],
           "source": "mix of " + ", ".join(ids)}
    dst = ROOT / "state" / "styles" / f"{rec['id']}.json"
    dst.write_text(json.dumps(rec, indent=1))
    return dst


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["mix"] and 3 <= len(a) <= 4:
        print(mix(a[1:])); sys.exit(0)
    if a[:1] == ["list"]:
        print("\n".join(recipes()))
    elif a[:1] == ["apply"] and len(a) >= 3:
        r = recipes()
        rec = random.choice(list(r.values())) if a[2] == "random" else r[a[2]]
        beat = json.loads((ROOT / f"pipeline/custom_beats/{a[1]}.json").read_text())
        out = apply_recipe(beat, rec)
        assert out["css"] != beat["css"] or not HEX.search(beat["css"]), "no colour changed"
        p = Path(a[3]) if len(a) > 3 else ROOT / f"state/styled_beats/{out['slug']}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, indent=1))
        print(p)
    else:
        sys.exit(__doc__)
