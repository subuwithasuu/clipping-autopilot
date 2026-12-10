"""Free-LLM scene plan -> template fields. One JSON per obj3d beat {scene, mascot_pose, objects[], camera, look}; validated against fixed sets, bad/missing values fall back to
obj3d.bind's defaults (never fails). Templates = Blender scene layers (assets/scenes) + 3D object sprites (assets/obj3d) + mascot poses + camera + look overlay, all rendered by hf_panel/hf_clip."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOOKS = ["none", "halftone", "glitch", "thermal", "duotone"]
CAMS = ["push", "pan", "drift"]
POSES = ["none", "h_wave", "h_confident", "h_cheer", "h_think", "h_shock", "m_wave", "m_point", "m_cheer", "m_think", "m_shrug"]
SCHEMA = {"type": "OBJECT", "properties": {"beats": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "i": {"type": "INTEGER"}, "scene": {"type": "STRING"}, "mascot_pose": {"type": "STRING"}, "objects": {"type": "ARRAY", "items": {"type": "STRING"}},
    "camera": {"type": "STRING"}, "look": {"type": "STRING"}}, "required": ["i", "scene", "objects"]}}}, "required": ["beats"]}


def refine(client, segments: list[dict]) -> int:
    """Mutates obj3d beats in place; returns how many fields the LLM plan contributed."""
    bs = [(i, s["beat"]) for i, s in enumerate(segments) if s.get("beat", {}).get("type") == "obj3d"]
    if not bs:
        return 0
    scenes = sorted(p.name.split("_")[0] for p in (ROOT / "assets" / "scenes").glob("*_far.jpg"))
    objs = sorted(p.stem for p in (ROOT / "assets" / "obj3d").glob("*.png") if not p.stem.startswith(("m_", "h_")))
    try:
        from pick_moments import ask
        j = ask(client, f"""Plan a short motion-graphics reel beat by beat. For each beat choose: scene (one of {scenes}), objects (1-2 from {objs}) that visualise the beat's keyword literally,
mascot_pose (one of {POSES}, 'none' for about 60% of beats; pick by emotion), camera (one of {CAMS}), look (one of {LOOKS}; use halftone/glitch/thermal/duotone ONLY on the first beat and the punchline beat, 'none' otherwise).
Vary scenes (no repeat in a row). BEATS: {json.dumps([{"i": i, "text": b.get("text"), "object_now": b.get("object")} for i, b in bs])}
JSON: {{"beats":[{{"i":n,"scene":"..","objects":[".."],"mascot_pose":"..","camera":"..","look":".."}}]}}""", SCHEMA)
        plan = {int(x["i"]): x for x in j.get("beats", []) if isinstance(x, dict) and "i" in x}
    except Exception as e:  # noqa: BLE001
        print("scene plan failed, defaults kept:", str(e)[:100])
        plan = {}
    n = 0
    for k, (i, b) in enumerate(bs):
        p = plan.get(i, {})
        if p.get("scene") in scenes: b["scene"] = p["scene"]; n += 1
        ob = [o for o in (p.get("objects") or []) if o in objs]
        if ob: b["object"] = ob[0]; b["object2"] = ob[1] if len(ob) > 1 else b.get("object2"); n += 1
        if p.get("mascot_pose") in POSES and (k % 5) in (1, 3): b["mascot"] = None if p["mascot_pose"] == "none" else p["mascot_pose"]; n += 1
        elif (k % 5) not in (1, 3): b["mascot"] = None   # cap ~40% of beats
        b["camera"] = p.get("camera") if p.get("camera") in CAMS else CAMS[k % 3]
        lk = p.get("look") if p.get("look") in LOOKS else "none"
        b["look"] = lk if (k == 0 or k == len(bs) - 1) and lk != "none" else ("none" if lk == "none" or 0 < k < len(bs) - 1 else lk)
    return n
