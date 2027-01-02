#!/usr/bin/env python3
"""The automatic director believes nothing: invented quotes, invented numbers, weak first pictures, burned-in text and forbidden words are refused; the owner's answer is read right and nobody else's counts."""
import contextlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

import yaml

R = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(R / "scripts"), str(R / "pipeline")]
import owner_yes as Y  # noqa: E402
import recipe_director as D  # noqa: E402

real_gh = Y.gh

shots = {"f": [{"n": 0, "a": 0, "b": 4, "what": "crane drops a house", "x": .5, "strong": 8, "text": False}, {"n": 1, "a": 4, "b": 9, "what": "man talks", "x": .4, "strong": 4, "text": False}, {"n": 2, "a": 9, "b": 12, "what": "title", "x": .5, "strong": 7, "text": True}, {"n": 3, "a": 12, "b": 20, "what": "bed", "x": .5, "strong": 5, "text": False}]}
words = {"f": [("This", 4.5, 4.7), ("house", 4.7, 5.0), ("costs", 5.0, 5.3), ("$50,000.", 5.3, 6.0)]}
shot = lambda n, sec=2.5, **k: {"film": "f", "n": n, "skip": 0, "seconds": sec, "speed": 1, "quote": "", "fx": "whoosh", "note": ""} | k
m = {"name": "Rent is Dead!", "winner": "abc", "why_people_stop": "w", "headline": ["I stopped", "paying *RENT* 😭"], "title": "I stopped paying rent 😭 #house", "caption": "Would you?", "whole_house_view": False,
     "shots": [shot(0), shot(1, quote="this house costs $50,000"), shot(3, 4), shot(3, 3, skip=4, note="bedroom ✅"), shot(0, 3)], "chat": [{"shot": 0, "who": "them", "text": "rent is up $700"}, {"shot": 3, "who": "me", "text": "bye"}], "turn_shot": 2, "music": "phonk"}
rule = {"clip": {"min_seconds": 10, "max_seconds": 60, "required_mentions": ["@boxabl"], "required_hashtags": ["#home"]}}
cfg = {"rules": "", "facts": [], "must_show": "house", "never": r"\bstock\b"}
make = lambda **k: D.dress(D.order_of(m | k, "boxabl", shots, words), rule["clip"])
bad = lambda o, old=(): D.problems(o, rule, cfg, shots, words, list(old))
o = make()
assert bad(o) == [], bad(o)
wrong = make(shots=[*m["shots"][:3], shot(3, 3, skip=4, note="ROOF GOES UP"), m["shots"][4]]); assert any("ROOF GOES UP" in b and "bed" in b for b in bad(wrong)), bad(wrong)      # 2 Jan 2027: a wall was lifted, the label said roof, and the viewer did not see it
assert o["id"] == "boxabl-rent-is-dead" and o["title"] == "I stopped paying rent 😭 @boxabl #Shorts" and o["caption"] == "Would you? @boxabl\n\n#home"
assert o["shots"][1]["in"] == 4.44 and o["shots"][1]["out"] == 6.14 and o["bubbles"][0]["until"] == o["music"]["turn"] and o["notes"][0]["text"] == "bedroom ✅"
assert D.two_lines(["House built in under *1 HOUR?* ⏱️"]) == ["House built in", "under *1 HOUR?* ⏱️"] and D.two_lines(["I stopped", "paying *RENT*"]) == ["I stopped", "paying *RENT*"] and D.two_lines(["They dropped a *WHOLE HOUSE* right here"]) == ["They dropped a *WHOLE*", "*HOUSE* right here"]
try:
    make(shots=[*m["shots"], shot(1, quote="this house is free")]); raise SystemExit("an invented quote went through")
except ValueError:
    pass
for k, word in (({"headline": ["Only *$9,999*"]}, "9,999"), ({"shots": [shot(1), *m["shots"]]}, "weak"), ({"shots": [*m["shots"], shot(2)]}, "burned"), ({"title": "best stock tip"}, "forbidden"), ({"headline": ["no key word"]}, "key"), ({"shots": m["shots"][:2]}, "seconds")):
    assert any(word in b for b in bad(make(**k))), (word, bad(make(**k)))
long = {"f": [(w, 4.2 + i * .5, 4.6 + i * .5) for i, w in enumerate("you open the box and one hour later it is a home".split())]}      # 5.4 seconds of talking
v = D.order_of(m | {"shots": [shot(0), shot(1, quote="you open the box and one hour later it is a home"), shot(3, 1.5, note="gone"), shot(3, 3, skip=4, note="gone too"), shot(0, 3, note="stays")]}, "boxabl", shots, long)
one = v["voice"][0]; man = v["shots"][1]
assert 1.9 < man["out"] - man["in"] < 2.7 and one["in"] == man["out"] and abs(one["at"] - (2.5 + man["out"] - man["in"])) < .04 and [n["text"] for n in v["notes"]] == ["stays"], v      # he is seen for two seconds, then the pictures run over his words
assert "voice" not in o
buy = {"f": [(w, 4.2 + i * .5, 4.6 + i * .5) for i, w in enumerate("you open the box and one hour later buy our stock now".split())]}
v = D.order_of(m | {"shots": [shot(0), shot(1, quote="you open the box and one hour later buy our stock now"), shot(3, 1.5), shot(3, 3, skip=4), shot(0, 3)]}, "boxabl", shots, buy)
assert v["voice"] and any("forbidden word: stock" in b for b in D.problems(D.dress(v, rule["clip"]), rule, cfg, shots, buy, [])), "a word the brand forbids may not be spoken either"
assert any("swear word: fucking" in b for b in D.problems(D.dress(v, rule["clip"]), rule, cfg, shots, {k: [*w, ("fucking", v["voice"][0]["in"] + .2, v["voice"][0]["in"] + .5)] if k == v["voice"][0]["src"] else w for k, w in words.items()}, []))
say = lambda text: {"f": [(w, i * .3, i * .3 + .25) for i, w in enumerate(text.split())]}
boss, list_ = say("and once we are fully dialed in with factory two, I'm thinking around 15 minutes to build a complete home"), say("such a big wait list now for the product that's got over 160,000 names on it")
assert "15 minutes" in D.only_a_hope("15", boss) and D.only_a_hope("160,000", list_) == "" and D.only_a_hope("15", boss | {"g": say("this one took 15 minutes")["f"]}) == ""      # one clean sentence is enough
assert any("plan or a guess" in b for b in D.problems(D.dress(D.order_of(m | {"headline": ["A house", "in *15 MINUTES*"]}, "boxabl", shots, words), rule["clip"]), rule, cfg, shots, words | {"g": boss["f"]}, []))      # the reel of 31 Dec that was taken back
assert any("too slow" in b for b in bad(make(shots=[shot(0), shot(3, 8), shot(0), shot(0), shot(0)]))) and not any("too slow" in b for b in bad(o))
assert any("before" in b for b in bad(o, ["I stopped paying RENT"]))
# 2 Jan 2027: the same kitchen stood in 21 of 39 reels, and reels with one headline over a clip were shown to nobody
mute = make(shots=[shot(0), shot(3, 4), shot(3, 3, skip=4, note="bedroom ✅"), shot(0, 3), shot(3, 2, skip=2)], chat=[]); assert any("our own" in b for b in bad(mute)), bad(mute)      # nobody speaks, one label: a re-posted clip
assert not any("our own" in b for b in bad(o)), "somebody speaks with captions, that carries a story too"
with tempfile.TemporaryDirectory() as t:
    for k in range(5):
        (Path(t) / f"r{k}.yaml").write_text(yaml.safe_dump({"shots": [{"src": "f", "in": 13, "out": 15}, {"src": "f", "in": 1, "out": 2}][: 1 + (k < 2)]}))
    left = D.fresh(shots, Path(t), least=1); assert [x["n"] for x in left["f"]] == [0, 1, 2] and D.fresh(shots, Path(t), least=99) == shots      # five reels have shot 3: it rests. With too few shots left nothing is taken away
heard = []
def asked(extra):
    heard.append(extra); return [m] if extra else [m | {"shots": m["shots"][:2]}, m | {"shots": [shot(1, quote="invented words here")]}]
def attempt(x):
    try:
        o = make(**x); return o["id"], "; ".join(bad(o))
    except ValueError as e:
        return "", str(e)
assert D.repair(asked, attempt, 1, 10) == ["boxabl-rent-is-dead"] and len(heard) == 2, heard           # too short at first: the faults go back, the second order is good
assert "really on screen: 2.5, 1.7" in heard[1] and "nobody says this" in heard[1] and "at least 12 seconds" in heard[1], heard[1]
assert D.repair(lambda extra: [m | {"shots": m["shots"][:2]}], attempt, 1, 10) == []                   # never good: it gives up after three rounds
assert D.good({"stops_the_thumb": 8, "clear_without_sound": 7, "makes_you_feel": 7}) and not D.good({"stops_the_thumb": 8, "clear_without_sound": 7, "makes_you_feel": 7, "text_errors": ["x"]})

v = Y.verdicts
assert v("yes", 2) == {1: (True, ""), 2: (True, "")} and v("Yes 1, 3", 3) == {1: (True, ""), 3: (True, "")}
assert v("yes 1\nno 2 the text is too small", 2) == {1: (True, ""), 2: (False, "the text is too small")}
assert v("no, the text is not good", 1) == {1: (False, "the text is not good")} and v("I will look later, ok?", 1) == {} and v("yes 9", 2) == {}
assert Y.own_words("yes 1\n\nOn Thu, someone wrote:\n> no 2") == "yes 1"
with tempfile.TemporaryDirectory() as t:
    Y.QUEUE, Y.ASKED, said = Path(t) / "q.json", Path(t) / "a.json", []
    Y.gh = lambda *a: said.append(a) or ""
    Y.ASKED.write_text(json.dumps({"7": ["boxabl-a", "boxabl-b"]}))
    def comment(who, text):
        Y.QUEUE.write_text(json.dumps([{"id": i, "campaign": "boxabl", "status": "asked"} for i in ("boxabl-a", "boxabl-b")])); f = Path(t) / "e.json"; f.write_text(json.dumps({"issue": {"number": 7}, "comment": {"user": {"login": who}, "body": text}})); os.environ["GITHUB_EVENT_PATH"] = str(f); Y.answer(); return json.loads(Y.QUEUE.read_text())
    assert all(x["status"] == "asked" for x in comment("stranger", "yes")) and not said
    one = [{"id": "p", "campaign": "parrot-finance", "status": "asked", "channels": ["dealdeskdaily"], "instagram": "posted", "cleared": {"youtube": ["dealdeskdaily"]}}]; Y.apply(one, ["p"], {1: (True, "")})
    assert one[0]["channels"] == ["dealdeskdaily"] and one[0]["instagram"] == "posted" and one[0]["youtube"] == "ready", one      # already on Instagram: never there again; the chosen channel stays
    two, sent = [{"id": "p", "campaign": "parrot-finance", "status": "asked", "channels": ["pitchroomdaily"], "caption": "c"}], []; lines = Y.apply(two, ["p"], {1: (True, "")}, sent)
    assert not two and "brand" in lines[0] and (sent[0]["status"], sent[0]["pages"], sent[0]["channels"], sent[0]["owner_yes"], sent[0]["uploaded"]) == ("ready", ["pitchroomdaily-d7h", "pitchroomdaily"], ["pitchroomdaily"], True, True), (two, sent, lines)      # Parrot wants drafts first: the owner's yes sends it to the brand, for this channel
    many = [{"id": f"d{i}", "campaign": "parrot-finance", "status": "asked"} for i in range(4)]; out_ = []; Y.apply(many, [f"d{i}" for i in range(4)], {i: (True, "") for i in range(1, 5)}, out_); ch_ = [x["channels"][0] for x in out_]
    assert len(set(ch_)) == min(4, len({c for c, v in Y.youtube().items() if "parrot-finance" in v["campaigns"] and not v.get("weak") and not v.get("no_new")} - Y.keyless())), ch_                  # drafts that wait count as well, so four drafts do not all go to one channel
    two = [{"id": "p", "campaign": "parrot-finance", "status": "asked", "channels": ["pitchroomdaily"], "caption": "c", "instagram": "posted"}]; Y.apply(two, ["p"], {1: (True, "")}, sent); assert sent[1]["pages"] == ["pitchroomdaily-d7h"], sent      # on Instagram already: only the YouTube channel is new for the brand
    assert "sends them there" in " ".join(Y.key_note([sent[0]], [])) and "already said yes" in " ".join(Y.key_note([sent[0] | {"cleared": {"youtube": ["pitchroomdaily"]}}], []))
    assert Y.unasked([{"id": i, "campaign": c, "status": s} for i, c, s in (("a", "x", "asked"), ("b", "y", "asked"), ("c", "x", "asked"), ("d", "x", "ready"))], {"7": ["a"]}) == {"y": ["b"], "x": ["c"]}
    many = [{"id": f"m{i}", "campaign": "x", "status": "asked", "hook": f"h{i % 9}", "cleared": {"youtube": ["t"]}, "channels": ["t"]} for i in range(20)]
    assert Y.unasked(many, {"7": ["m0", "m1"]}) == {"x": ["m2", "m3", "m4", "m5"]}, "six at a time, those already in a question count"
    assert Y.unasked([{"id": "ig", "campaign": "x", "status": "asked", "hook": "h", "cleared": {"youtube": [], "instagram": ["p"]}}, many[0] | {"hook": "h"}], {}) == {"x": ["m0"]}, "only what a channel can post, and it must not take the headline of a reel that can"
    q = comment(Y.OWNER, "yes 1\nno 2 boring")
    assert q[0]["youtube"] == "ready" and "channels" not in q[0] and q[1]["why_not"] == "boring" and "youtube" not in q[1] and said[-1][:2] == ("issue", "close")

# the owner, 31 Dec 2026: "i cant approve everything so you post it". With ask_owner off the same reels go out without a mail, a brand that wants drafts still sees them first
Y.asks_first, was_asks = (lambda: False), Y.asks_first; box = Path(tempfile.mkdtemp()); (box / "state").mkdir(); keep_ = (Y.QUEUE, Y.ASKED); Y.QUEUE, Y.ASKED = box / "state" / "post_queue.json", box / "state" / "reel_asks.json"
Y.QUEUE.write_text(json.dumps([{"id": "n1", "campaign": "boxabl", "status": "asked", "hook": "h1"}, {"id": "n2", "campaign": "parrot-finance", "status": "asked", "hook": "h2"}, {"id": "n3", "campaign": "boxabl", "status": "rejected", "hook": "h3"}]))
Y.gh = lambda *a: (_ for _ in ()).throw(AssertionError("no mail, no upload of films that are not here: " + " ".join(a)))
with contextlib.redirect_stdout(io.StringIO()) as said: Y.ask(["n1", "n2", "n3"])
now_, sent_ = {x["id"]: x for x in json.loads(Y.QUEUE.read_text())}, json.loads((box / "state" / "draft_queue.json").read_text())
assert now_["n1"]["status"] == "approved" and now_["n1"]["youtube"] == "ready" and "n2" not in now_ and sent_[0]["id"] == "n2" and sent_[0]["owner_yes"] and now_["n3"]["status"] == "rejected" and not Y.ASKED.exists(), (now_, sent_)
assert "without asking" in now_["n1"]["note"], now_["n1"]
Y.asks_first, (Y.QUEUE, Y.ASKED), Y.gh = was_asks, keep_, real_gh
assert yaml.safe_load((R / "config" / "autopilot.yaml").read_text())["ask_owner"] is False and Y.asks_first() is False
# which channels can post: the server's own list, before it exists the word "new" in the settings
yt_, root_ = Y.youtube, Y.ROOT; Y.youtube = lambda: {"a": {"campaigns": ["boxabl"]}, "b": {"campaigns": ["boxabl"], "new": True}}; Y.ROOT = box
assert Y.keyless() == {"b"} and Y.channel_for("boxabl", []) == "a"; (box / "state" / "channel_keys.json").write_text('["b"]'); assert Y.keyless() == {"a"} and Y.channel_for("boxabl", []) == "b"
Y.youtube, Y.ROOT = yt_, root_
# enough = what the campaign's channels post in six days, or four that wait for an answer
wait_ = lambda n, **k: [{"campaign": "boxabl", **k} for _ in range(n)]
assert D.enough(wait_(4, status="asked"), "boxabl") and not D.enough(wait_(17, status="approved", youtube="ready"), "boxabl", posts_a_day=3) and D.enough(wait_(18, status="approved", youtube="ready"), "boxabl", posts_a_day=3) and not D.enough(wait_(9, status="posted", youtube="https://x"), "boxabl", posts_a_day=3)

# four mails answered within a minute: GitHub cancels a run that waits in line behind another one, and its yes would be lost. So no line; scripts/push.sh joins what runs at the same time
w = yaml.safe_load((R / ".github/workflows/owner-yes.yml").read_text()); assert "concurrency" not in w and "scripts/push.sh" in w["jobs"]["answer"]["steps"][-1]["run"]

# a reel waits for whichever channel of its campaign is free first: tied to one channel it would wait for ever when that channel dies. Only a brand's yes names the channel
# a yes for a campaign whose only channel still needs the owner's sign-in is kept and says so
with tempfile.TemporaryDirectory() as t:
    keep, Y.ROOT = Y.ROOT, Path(t); (Y.ROOT / "config").mkdir(); (Y.ROOT / "config/channels.yaml").write_text("youtube: {a: {campaigns: [boxabl]}, b: {campaigns: [boxabl], new: true}, c: {campaigns: [pokemon], new: true}, d: {campaigns: [parrot], weak: true}}")
    q = [{"id": i, "campaign": c, "status": "asked"} for i, c in (("x", "boxabl"), ("y", "pokemon"), ("z", "parrot"))]; said = Y.apply(q, ["x", "y", "z"], {1: (True, ""), 2: (True, ""), 3: (True, "")}); Y.ROOT = keep
    assert [x.get("channels") for x in q] == [None] * 3 and [x.get("youtube") for x in q] == ["ready", "ready", None] and "sign in" in said[1] and "sign in" not in said[0] and "no YouTube channel" in said[2], (q, said)

# the question itself says when a channel still needs the owner's sign-in
Y.youtube = lambda: {"a": {"campaigns": ["boxabl"]}, "c": {"campaigns": ["pokemon"], "new": True}}; Y.keyless = lambda: {"c"}      # not the live list of the server
assert "sign in" in " ".join(Y.key_note([{"id": "y", "campaign": "pokemon"}], [])) and Y.key_note([{"id": "x", "campaign": "boxabl"}], []) == []

# the writer: the two good Gemini models, then the big free ones, the small one only at the very end
used = []
def one(client, parts, schema, models, heat): used.append(models[0]); return [{"n": 1}] if models[0].endswith("lite") else None
def other(prompt, schema, tier, model): used.append(model); return (_ for _ in ()).throw(RuntimeError("HTTP 429")) if tier == "nvidia" else {"orders": [{"n": 2}]}
assert D.write(None, "text", {"type": "ARRAY"}, .6, one, other) == [{"n": 2}] and used == ["gemini-3.6-flash", D.WRITERS[0][1], D.WRITERS[1][1]], used
used.clear(); assert D.write(None, "text", {"type": "ARRAY"}, .6, one, lambda *a: (_ for _ in ()).throw(RuntimeError("down"))) == [{"n": 1}] and used[-1] == "gemini-3.5-flash-lite", used

# only a good model judges. None left today: nothing more is kept, what was kept before stays, and the idea is free again tomorrow
from types import SimpleNamespace as N  # noqa: E402
seen, used = [], []
assert D.repair(lambda extra: [1, 2, 3], lambda m: seen.append(m) or (("a", "") if m == 1 else (_ for _ in ()).throw(D.NoViewer())), 3, 15) == ["a"] and seen == [1, 2], seen
D.ask = lambda client, parts, schema, models=None, **k: used.append(models)
import second_look; heard, answer = [], [None]; second_look.look = lambda film, rules, said: heard.append(said) or answer[0]      # Google has nothing left: the reserve viewer is asked, and when it has nothing either there is no reel
try:
    D.judge(N(files=N(upload=lambda file: N(state=N(name="ACTIVE"), uri="u", name="n"))), Path("x.mp4"), o, cfg); raise SystemExit("a reel went through without a good viewer")
except D.NoViewer:
    assert used == [["gemini-3.6-flash", "gemini-3.5-flash"]], used
answer[0] = {"stops_the_thumb": 8, "clear_without_sound": 8, "makes_you_feel": 8}; w = {o["shots"][0]["src"]: [["hello", o["shots"][0]["in"], o["shots"][0]["in"] + .2], ["later", 99999, 99999.5]]}; o["shots"][0]["say"] = True
assert D.judge(N(files=N(upload=lambda file: N(state=N(name="ACTIVE"), uri="u", name="n"))), Path("x.mp4"), o, cfg, w) == answer[0] and heard[0] == "" and heard[1] == "hello", heard      # and it is told what the voice says in those seconds, no more

# a film made by hand: the command reads its order, and refuses what would be posted wrongly
with tempfile.TemporaryDirectory() as t:
    r = Path(t); (r / "campaigns/pokemon-clipping/reels").mkdir(parents=True); (r / "work/recipes").mkdir(parents=True); line = [{"id": "old", "hook": "Ran *already* 😳"}]; (r / "campaigns/pokemon-clipping/rules.yaml").write_text("clip: {min_seconds: 10, max_seconds: 60}")
    def made(i, *head, later=0, sec=12):
        f, film = r / f"campaigns/pokemon-clipping/reels/{i}.yaml", r / f"work/recipes/{i}.mp4"
        f.write_text(yaml.safe_dump({"headline": list(head), "title": f"{i} #Shorts", "caption": "c", "shots": [{"src": "fresh1/1", "in": 2, "out": 2 + sec * 2, "speed": 2}]}, allow_unicode=True)); film.write_bytes(b"x"); os.utime(film, (film.stat().st_mtime + 9 - later,) * 2)
    made("a", "*$940* for", "this?"); made("b", "two"); made("stale", "three", later=99); made("twin", "ran already"); made("short", "four", sec=9)
    Y.add(r, ["a", "b"], line)
    assert [x["id"] for x in line] == ["old", "a", "b"] and {k: line[1][k] for k in ("campaign", "file", "hook", "title", "source", "status", "hook_style")} == {"campaign": "pokemon-clipping", "file": "work/recipes/a.mp4", "hook": "*$940* for this?", "title": "a #Shorts", "source": "fresh1/1", "status": "asked", "hook_style": "recipe"}, line
    for wrong, says in (["a"], "already"), (["stale"], "older"), (["twin"], "headline"), (["nowhere"], "no order"), (["short"], "9.0 s, the brand wants 10 to 60"):
        try:
            Y.add(r, wrong, line); raise AssertionError(f"{wrong} got into the line")
        except SystemExit as e:
            assert says in str(e) and len(line) == 3, e

# four reels already wait for the owner's answer: no more until some are answered
assert D.enough([{"campaign": "boxabl", "status": "asked"}] * 4, "boxabl") and not D.enough([{"campaign": "boxabl", "status": "asked"}] * 3 + [{"campaign": "pokemon", "status": "asked"}], "boxabl")
print("PROVEN")
