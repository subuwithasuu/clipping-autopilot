"""The reserve viewer (scripts/second_look.py): asked only when Google's good models have nothing left, the next company when one is busy, no answer = no reel. No network. Run: python tests/test_second_look.py"""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent.parent / d) for d in ("scripts", "pipeline")]
import recipe_director as D  # noqa: E402
import second_look as S  # noqa: E402

film = Path(tempfile.mkdtemp()) / "a.mp4"; subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i", "testsrc=s=270x480:d=6:r=10", str(film)], check=True)
pics = S.sheets(film); assert len(pics) == 2 and all(p[:2] == b"\xff\xd8" and len(p) > 3000 for p in pics)                       # twelve moments on two pictures
asked, says = [], {}
S.call = lambda url, key, model, text, images: asked.append((model, len(images), text)) or (_ for _ in ()).throw(RuntimeError("429")) if says.get(model) is None else says[model]
S.VIEWERS = [("a", "u", "KEY_A", "one"), ("b", "u", "KEY_B", "two"), ("c", "u", "KEY_C", "three")]; S.os.environ |= {"KEY_A": "x", "KEY_C": "x"}; S.os.environ.pop("KEY_B", None)
full = {"stops_the_thumb": 8, "clear_without_sound": 8, "makes_you_feel": 7, "text_errors": [], "wrong_or_stray_pictures": [], "breaks_a_rule": [], "untrue": []}
assert S.look(film, "RULES", "what is said") is None and [m for m, *_ in asked] == ["one", "three"]                                   # without a key it is not asked; nobody answers
says["three"] = full; asked.clear(); v = S.look(film, "RULES", "what is said"); assert v == full | {"viewer": "three"} and asked[0][1] == 2 and "RULES" in asked[0][2] and "what is said" in asked[0][2] and D.good(v)
says["one"] = {"stops_the_thumb": 9}; assert S.look(film, "r", "")["viewer"] == "three"                                               # half an answer is none
says["one"] = full | {"wrong_or_stray_pictures": ["a wooden house of somebody else"]}; assert not D.good(S.look(film, "r", ""))
print("PROVEN")
