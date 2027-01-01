#!/usr/bin/env python3
"""The reel builder: whole frames, captions on the reel's clock, numbers and sentences kept together, words outside a cut left out, every order file of ours complete and true to its brand's rules."""
import sys
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "scripts"))
import recipe_reel as B  # noqa: E402

shots = [{"src": "v", "in": 10, "out": 12, "say": True}, {"src": "v", "in": 30, "out": 33, "speed": 1.5}, {"src": "w", "in": 5, "out": 6.01}]
assert B.lengths(shots) == [(0, 2), (2, 4), (4, 4 + 30 / 30)], B.lengths(shots)
ws = B.joined([("for", 10.1, 10.3), ("$50", 10.3, 10.6), (",000.", 10.6, 10.9), ("Let's", 11.0, 11.2), ("go", 11.2, 11.4), ("boxable", 11.5, 11.9), ("And", 11.97, 12.2), ("late", 12.5, 12.8)])
assert ws[1] == ("$50,000.", 10.3, 10.9)
caps = B.spoken(shots, {"v": ws})
assert [c["text"] for c in caps] == ["for $50,000", "Let's go BOXABL"], caps
assert abs(caps[0]["at"] - .1) < 1e-6 and caps[0]["until"] <= caps[1]["at"] < 2 and caps[1]["until"] <= 2
over = B.spoken([{"src": "v", "in": 0, "out": 5}], {"v": ws}, [{"src": "v", "in": 10, "out": 11, "at": 3}])
assert [round(c["at"], 2) for c in over] == [3.1], over
s = {"in": 10, "out": 12}
assert B.steady(s, []) == s and B.steady(s, [1.0]) == s and B.steady(s, [.2]) == {"in": 10.24, "out": 12.24} and B.steady(s, [1.8]) == {"in": 9.76, "out": 11.76} and B.steady(s | {"say": True}, [.2])["in"] == 10
w = B.Words({"headline": ["a *b*"], "notes": [{"at": 1, "until": 2, "text": "x"}], "clock": [[0, 0], [2, 120]], "clock_hold": .5}, [])
assert w.state(0) == w.state(.01) and w.state(.5) != w.state(1.0) and w.clock(1) == "01:00" and w.clock(2.4) == "02:00" and w.clock(3) == ""
assert B.words_img("a", 60).width < B.words_img("a *b*", 60).width and B.fit("x" * 80, 90, 900).width <= 905

# a board of prices that jump (Pokemon: black text on a white box in the brand's font, no filter on the picture)
w = B.Words({"headline": ["a *b*"], "box": True, "tall": 1600, "board": {"y": 250, "boxes": [{"n": 2, "name": "app $1", "steps": [[1, "$4"], [2, "$42"]]}, {"n": 1, "name": "app $7", "steps": [[3, "$9"]]}]}}, [])
assert w.board(0) == ((-1, 0), (-1, 0)) and w.board(1.5) == ((0, 3), (-1, 0)) and w.board(2.0)[0] == (1, 0) and w.board(9) == ((1, 3), (0, 3)), w.board(2.0)
assert w.state(0) == w.state(.5) != w.state(1.0) and w.head.getpixel((w.head.width // 2, 3)) == (255, 255, 255, 255)
early, late = w.page(0), w.page(9); assert early.getpixel((60, 250))[3] < 200 and late.getpixel((60, 250)) == (255, 255, 255, 255) and early.tobytes() != late.tobytes() and w.label(1, -1) == "" and w.label(1, 0) == "app $7"      # number 1 keeps its secret; a box that waits is pale, a price makes it white
assert B.font(50).getname()[0] == "TikTok Sans" and B.Words({"headline": ["a"]}, []) and B.font(50).getname()[0] == "Montserrat"
assert "eq=" in B.look({}) and "unsharp" in B.look({}) and B.look({"plain": True}) == ""

# pictures that belong to a running sound (a live show) are never moved, or the lips are off
assert B.steady({"in": 5, "out": 7}, [.3])["in"] == 5.34 and B.steady({"in": 5, "out": 7, "sync": True}, [.3])["in"] == 5

# a phone film with the full brightness range between others: its bars stay as black as theirs, or the edges flicker
import subprocess as _sp, tempfile as _tf  # noqa: E402
with _tf.TemporaryDirectory() as _t:
    _d = Path(_t); _black = []
    for _k, _r in (("tv", "yuv420p"), ("pc", "yuvj420p")):
        _sp.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", "color=gray:s=270x480:d=1", "-pix_fmt", _r, "-color_range", _k, str(_d / f"{_k}.mp4")], check=True)
        B.cut(_d / f"{_k}.mp4", {"in": 0, "out": .3}, 6, _d / f"{_k}_out.mp4", 1000, 400)
        _black.append(_sp.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(_d / f"{_k}_out.mp4"), "-frames:v", "1", "-vf", "extractplanes=y,crop=2:900:500:300", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout)
    assert _black[0][0] == _black[1][0] and abs(_black[0][-1] - _black[1][-1]) <= 2, (_black[0][0], _black[1][0], _black[0][-1], _black[1][-1])

# the number of a place never covers a letter of the card's name ("yranitar", 31 Dec)
ink = lambda im: sum(p[3] > 200 and max(p[:3]) < 60 for p in im.getdata())  # noqa: E731
box = lambda name: B.Words({"headline": ["a"], "box": True, "board": {"boxes": [{"n": 1, "name": name, "steps": [[0, "$870"]]}]}}, []).price(0, 0, 194, True)  # noqa: E731
assert abs(ink(box("Tyranitar")) - ink(box("")) - ink(B.fit("Tyranitar", 38, 170, fill=B.BLACK, key=B.BLACK))) < 25, (ink(box("Tyranitar")), ink(box("")))

for f in sorted((R / "campaigns").glob("*/reels/*.yaml")):
    o, rule = yaml.safe_load(f.read_text()), yaml.safe_load((f.parent.parent / "rules.yaml").read_text())
    text, sec, clip = f"{o['title']} {o['caption']}", B.lengths(o["shots"])[-1][1], rule.get("clip", {})
    assert o["id"] == f.stem and o["campaign"] == f.parent.parent.name and len(o["title"]) <= 95, f.name
    assert all(m.lower() in o["caption"].lower() for m in clip.get("required_mentions", []) + clip.get("required_hashtags", [])), (f.name, "a mention is missing")
    assert clip.get("min_seconds", 5) <= sec <= clip.get("max_seconds", 60), (f.name, sec)
    assert "kanye" not in text.lower() and all(s["out"] > s["in"] for s in o["shots"]) and o.get("headline"), f.name

# four shots of one film are cut at the same time: the film is fetched once, and nobody reads half a film (cloud run of 31 Dec: "file exists")
import tempfile, time  # noqa: E402, E401
with tempfile.TemporaryDirectory() as d:                                    # a brand that wants its logo on every reel (Psyopanime)
    B.Image.new("RGBA", (400, 200), (255, 0, 0, 255)).save(f"{d}/logo.png"); im = B.Words({"logo": {"file": f"{d}/logo.png", "wide": 300, "y": 1700}}, []).page(1)
    assert im.getbbox() == (390, 1625, 690, 1775), im.getbbox()
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
with tempfile.TemporaryDirectory() as t:
    keep, B.ROOT, got = (B.ROOT, B.sh), Path(t), []
    def slow(*a, **k):
        f = Path(a[a.index("--dir") + 1]) / a[a.index("--pattern") + 1]; got.append(f); assert not f.exists(), "file exists"
        f.write_bytes(b"half"); time.sleep(.05); f.write_bytes(b"whole film")
    B.sh = slow
    with ThreadPoolExecutor(4) as ex:
        read = list(ex.map(lambda _: B.source("boxabl", "v").read_bytes(), range(4)))
    B.ROOT, B.sh = keep; assert len(got) == 1 and set(read) == {b"whole film"}, (len(got), read)
# a clip whose sound starts late (or has a hole) keeps the film's clock: otherwise every word sits too early and a cut word is still heard
with tempfile.TemporaryDirectory() as t:
    f = Path(t) / "late.mp4"; B.sh("ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=64x64:d=3", "-itsoffset", 1, "-f", "lavfi", "-i", "sine=440:d=2", f)
    x = B.pcm(f, 16000); assert abs(len(x) / 16000 - 3) < .1 and abs(x[:15000]).max() < .01 < abs(x[17000:20000]).max(), len(x) / 16000
    y = B.pcm(f, 16000, "-ss", .5, "-t", 1); assert abs(y[:7000]).max() < .01 < abs(y[9000:]).max(), len(y)
assert B.EMOJI.findall("last call ⏱️ 🔨 ✅ ⏰") == ["⏱️", "🔨", "✅", "⏰"]      # the clock signs stood there as empty boxes
# a swear word that would be heard stops the reel, with or without captions; cut out, or in a shot without sound, it does no harm
say = [["what", 1.0, 1.2], ["a", 1.2, 1.3], ["fucking", 1.3, 1.6], ["card", 1.6, 2.0]]; shot = lambda a, b, **k: {"shots": [{"src": "a", "in": a, "out": b} | k]}
assert B.rude(shot(0, 3, say=True), {"a": say}) == B.rude(shot(0, 3, say=True, mute_words=True), {"a": say}) == ["fucking at 1.3 s of a"] and B.rude({"shots": [], "voice": [{"src": "a", "in": 1, "out": 2, "at": 4}]}, {"a": say})
assert not B.rude(shot(0, 3), {"a": say}) and not B.rude({"shots": [*shot(.5, 1.3, say=True)["shots"], *shot(1.6, 3, say=True)["shots"]]}, {"a": say})
print("PROVEN")
