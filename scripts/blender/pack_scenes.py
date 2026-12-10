"""work/assets3d/scenes/*_far.jpg + *_near.png -> assets/scenes/ (jpg q80, png quantised). python scripts/blender/pack_scenes.py"""
import subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[2]; o = R / "assets" / "scenes"; o.mkdir(parents=True, exist_ok=True)
for f in (R / "work" / "assets3d" / "scenes").glob("*_far.jpg"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-q:v", "4", str(o / f.name)], check=True)
for f in (R / "work" / "assets3d" / "scenes").glob("*_near.png"):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), str(o / f.name)], check=True)
print(sorted(p.name for p in o.iterdir()))
