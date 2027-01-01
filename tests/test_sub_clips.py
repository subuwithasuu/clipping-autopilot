"""Orders from a brand's film (scripts/sub_clips.py): no hole between two scenes, the film's own logo stays outside, rude words are masked, spoken clips get captions. No film, no model. Run: python tests/test_sub_clips.py"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))
import sub_clips as S  # noqa: E402

T = Path(tempfile.mkdtemp()); (T / "films").mkdir(); (T / "films" / "a film.mp4").write_text(""); S.ROOT = T
D = {"campaign": "c", "films": "films", "tail": "#tag", "logo": {"file": "l.png", "wide": 200}}
C = {"id": "x", "film": "a_film", "parts": [[10.0, 16.0], [30.0, 33.0]], "headline": ["a", "b"], "title": "t", "caption": "c"}
scenes = {"a_film": [[9.0, 11.0, .02, .1], [11.3, 11.5, .9, .1], [12.0, 20.0, .98, 0], [29.0, 40.0, .5, .2]]}      # holes between the scenes, a flash of a few frames, people at both edges
subs = {"a_film": [[10.5, 12.0, "What the fuck is this"], [15.9, 17.0, "too late to be read"]]}

o = S.order(C, D, subs, scenes); shots = o["shots"]
for x, y in zip(shots, shots[1:]):
    assert abs(x["out"] - y["in"]) < .002 or y["in"] == 30.0, (x, y)                      # the picture never stops while the sound runs on
assert abs(sum(s["out"] - s["in"] for s in shots) - 9.0) < .01 and sum(v["out"] - v["in"] for v in o["voice"]) == 9.0
assert all(s["out"] - s["in"] >= .4 for s in shots)
F = S.FRAME
for s in shots:
    high = 1080 / s["zoom"]; wide = high * 1080 / o["tall"]; left, top = s["x"] * (1920 - wide), s["y"] * (1080 - high)
    assert left >= F["brand"] - 1 and left + wide <= 1921 and top >= F["clean"][0] - 1 and top + high <= F["clean"][1] + 1, (left, wide, top, high)      # the old logo on the left and the old words below are outside
words = " ".join(n["text"] for n in o["notes"]); assert "fuck" not in words and "f##k" in words and "too late" not in words, words
assert all(v["mute_words"] for v in o["voice"])                                           # the brand's subtitles are shown, not ours

spoken = S.order(C | {"ask": "why?"}, D | {"say": True, "logo": None, "frame": {"tall": 1180, "top": 380, "clean": [0, 858], "brand": 0}, "always": {"text": "Download", "y": 1632}}, {}, scenes)
assert not any("mute_words" in v for v in spoken["voice"]) and "logo" not in spoken and spoken["tall"] == 1180 and [n for n in spoken["notes"] if n["text"] == "Download"] == [{"at": 0, "until": 9.0, "text": "Download", "y": 1632}]
assert next(n for n in spoken["notes"] if n["text"] == "why?")["until"] == 9.0
print("PROVEN")
