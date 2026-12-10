"""Free-VLM frame judge (no image tokens for Claude): python scripts/vlm_look.py "<question>" img1 [img2 ...]  -> prints only the text verdict (<=700 chars)."""
import sys
sys.path.insert(0, "pipeline")
from vlm import ask_vision_json
j = ask_vision_json(sys.argv[1] + '\nAnswer as JSON {"verdict":"max 90 words","score":n(1-10)}', sys.argv[2:], max_tokens=500)
print(j.get("score"), str(j.get("verdict"))[:700])
