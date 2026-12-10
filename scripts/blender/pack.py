"""Pack work/assets3d/<name>/f_*.png (16 frames) into assets/obj3d/<name>.png (4x4 sprite sheet, 320 px frames, alpha) + assets/obj3d/index.json (keyword -> object).
Own-generated geometry (scripts/blender/factory.py): safe for the public repo. python scripts/blender/pack.py"""
import json, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
TAGS = {
 "chip": "chip silicon semiconductor processor cpu gpu intel nvidia apple tsmc microchip tech technology",
 "coin": "dollar money price cost cash pay paid revenue billion million profit fee salary earn dollars",
 "stack": "savings wealth margin coins income fees rich invest investment budget",
 "tower": "growth sales rank ranking compound scale bar bars skyscraper revenue grow growing",
 "rocket": "launch startup fast rise boost space speed rocket spacex ship",
 "globe": "world global market international worldwide country countries earth planet",
 "gear": "process system automation engine operations machine mechanism workflow",
 "bulb": "idea insight learn innovation creative think secret trick tip discover lesson",
 "shield": "protect safe risk security guarantee insurance defense safety",
 "lock": "secure locked private password secret hidden block",
 "trophy": "win winner best champion success award goal first top victory",
 "arrow": "increase up rise improve double triple percent more higher boost faster",
 "clock": "time minutes hours deadline focus day days years week timer pomodoro seconds",
 "heart": "love health customer emotion care happy loyalty",
 "question": "why how question mystery unknown wonder what",
 "brain": "mind brain psychology habit memory attention mental mindset thinking",
 "phone": "phone app mobile notification social scroll tiktok instagram",
 "laptop": "computer laptop work code software online remote email pc build",
 "factory": "factory manufacturing production industry plant supply made",
 "satellite": "satellite signal data network internet starlink orbit",
 "person": "person founder people man team customer boss ceo client employee",
 "pointer": "you look watch notice here point",
 "m_wave": "", "h_wave": "", "h_think": "", "h_cheer": "", "h_shock": "", "h_confident": "", "h_stand": "", "m_point": "", "m_cheer": "", "m_think": "", "m_shrug": "",
 "chart": "stats data numbers results compare chart percent statistics",
}
def main():
    out = ROOT / "assets" / "obj3d"; out.mkdir(parents=True, exist_ok=True); idx = {}
    for name, tags in TAGS.items():
        d = ROOT / "work" / "assets3d" / name
        if len(list(d.glob("f_*.png"))) < 16: continue
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(d / "f_%04d.png"), "-vf", "tile=4x4:color=0x00000000", "-frames:v", "1", str(out / f"{name}.png")], check=True)
        for t in tags.split(): idx.setdefault(t, name)
    (out / "index.json").write_text(json.dumps({"licence": "own-generated (scripts/blender/factory.py), CC0", "keywords": idx}, indent=1))
    print(len(list(out.glob("*.png"))), "sheets,", len(idx), "keywords")
main()
