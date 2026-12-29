#!/usr/bin/env python3
"""The test behind `supervisor.py --dry-run`. Start it from there: it works on copies in a temporary folder and sends, posts and changes nothing.

Real: cutting a source, transcription, story, one rendered reel with its checks, every mail text.
Simulated: the owner's answers, the post itself, a day of views.
"""
from __future__ import annotations

import csv
import datetime as dt
import difflib
import email
import email.policy
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if not os.environ.get("CLIPPING_DATA"):
    sys.exit("Run it with: python supervisor.py --dry-run")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import supervisor  # noqa: E402
from core import analyst_loop as A, approval, auth_vault, campaigns, clip_miner as CM, db, mailer, publisher, story_architect as SA  # noqa: E402
from core.settings import CFG, DATA, KIT, STATE, rules  # noqa: E402
import clip as CLIP  # noqa: E402

RID = "dry-run-sample"
REAL = [ROOT / "state" / x for x in ("post_queue.json", "draft_queue.json", "story_weights.json")] + sorted((ROOT / "campaigns").glob("*/posted.csv"))
START = time.time()


def ok(what: str, detail: str = "") -> None:
    print(f"ok  {time.time() - START:5.0f} s  {what}" + (f": {detail}" if detail else ""), flush=True)


def outbox(key: str) -> email.message.EmailMessage:
    f = DATA / "outbox" / (re.sub(r"[^\w.-]+", "_", key) + ".eml")
    m = email.message_from_bytes(f.read_bytes(), policy=email.policy.default)
    assert m["To"] == "owner@example.com" and m.get_body(("plain",)) and m.get_body(("html",)), key
    return m


def ago(hours: float) -> str:
    return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")


def metrics(rows: list[dict]) -> str:
    out = io.StringIO()
    w = csv.DictWriter(out, ["url", "checked_at", "hours_since_post", "views", "likes", "comments", "shares", "saves", "extra"]); w.writeheader()
    w.writerows({"checked_at": ago(0), "hours_since_post": 25, "likes": 1, "comments": 0, "shares": 0, "saves": 0, "extra": "{}", **r} for r in rows)
    return out.getvalue()


def sample() -> tuple[str, Path, list[str]]:
    """About 16 seconds of a source on this Mac that already has a transcript to compare with."""
    for name in ("parrot-finance", *campaigns.PROFILES):
        if campaigns.PROFILES[name]["mode"] != "clip" or name in CFG["one_use_per_moment"]:
            continue
        for src in campaigns.sources(name):
            side = campaigns.words_file(src)
            two = lambda m: len(SA.spoken_headlines([{"text": t} for t in SA.split(m["text"])], [], CFG["story"]["headline_max_words"])) > 1      # the second version needs another headline
            best = [m for m in CLIP.moments(CLIP.words_of(src, side), 15, 18, (), 12) if two(m)] if side or CLIP.cache_file(src).exists() else []
            if best:
                a, b = best[0]["in"] - 0.3, best[0]["out"] + 0.3
                out = DATA / "piece.mp4"
                out.parent.mkdir(parents=True, exist_ok=True)
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{max(0, a):.2f}", "-t", f"{b - a:.2f}", "-i", str(src), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
                return name, out, re.findall(r"[a-z0-9']+", best[0]["text"].lower())
    sys.exit("No campaign source with a transcript on this Mac.")


def main() -> int:
    before = {f: f.read_bytes() if f.exists() else b"" for f in REAL}
    c = db.open_db()
    want = {"reels", "posts", "views", "findings", "accounts", "picks", "mails", "runs"}
    assert want <= {r["name"] for r in db.rows(c, "SELECT name FROM sqlite_master WHERE type='table'")} and str(DATA) in db.rows(c, "PRAGMA database_list")[0]["file"].replace("/private", "") + str(DATA)
    ok("database", f"{len(want)} tables in a temporary copy")

    camp, piece, known = sample()
    words = CLIP.words_of(piece)
    heard = re.findall(r"[a-z0-9']+", " ".join(w["w"] for w in words).lower())
    same = difflib.SequenceMatcher(None, known, heard, autojunk=False).ratio()
    assert same > 0.75, f"transcription matches only {same:.0%}"
    ok("cut and transcribed", f"{camp}, {len(words)} words, {same:.0%} the same as the full transcript")

    b = SA.storyboard(str(piece), 0, words[-1]["e"], camp, None, use_llm=False)
    assert (b["teaser"] or b["roles"][0] == "HOOK") and b["roles"][-1] == "PAYOFF" and not SA.headline_problem(b["headline"], b["said"], [], CFG["story"]["headline_max_words"])
    ok("story", f"{' '.join(b['roles'])}, headline \"{b['headline']}\"")

    spec = CM.to_spec(b, RID)
    with ThreadPoolExecutor(1) as ex:
        reel = ex.submit(CM.build, spec)                       # the slow part, next to everything below
        row = CM.save(c, RID, spec, b, {"video": str(piece), "seconds": words[-1]["e"], "gate": None}, "clip")
        chain(c, camp, b, row)
        r = reel.result()
    assert r["ok"], r["log"]
    keep = ROOT / "data" / "dry-run.mp4"
    keep.parent.mkdir(exist_ok=True); shutil.copy(r["video"], keep)
    ok("sample reel rendered and checked", f"{r['seconds']:.0f} s long, gate {r['gate']}. Look at it: {keep}")

    assert all((f.read_bytes() if f.exists() else b"") == x for f, x in before.items()), "a real file was changed"
    ok("your queues, logs and weights are untouched")
    for rid in (RID, RID + "-b"):
        shutil.rmtree(KIT / "projects" / rid, ignore_errors=True)
    plans = KIT / "state" / "look_plans.json"
    plans.write_text(json.dumps({k: v for k, v in json.loads(plans.read_text()).items() if not k.startswith(RID)}, indent=0))
    CLIP.cache_file(piece).unlink(missing_ok=True)
    shutil.rmtree(DATA.parent, ignore_errors=True)
    print(f"ALL PASSED in {time.time() - START:.0f} s")
    return 0


def chain(c, camp: str, b: dict, row: dict) -> None:
    # ---- your yes, by mail
    assert dict(approval.ask(c)) == {RID: "file"}
    m = outbox(f"ask:{RID}")
    assert row["token"] in m["Subject"] and any(p.get_filename() for p in m.iter_attachments()) and "mailto:" in m.get_body(("html",)).get_content()
    assert approval.apply(c, "Someone <someone@example.com>", f"Re: {m['Subject']}", "yes") == ""
    assert approval.apply(c, "owner@example.com", "Re: Reel ready #000000000000", "yes") == ""
    assert approval.apply(c, "Owner <owner@example.com>", f"Re: {m['Subject']}", "Yes 👍\n\nOn Friday you wrote:\n> no") == f"{RID} approved"
    ok("approval mail", "your yes counts, a stranger's and a wrong code do not")

    # ---- where it goes next
    (STATE / "campaigns" / "joined.json").unlink(missing_ok=True)                        # whatever is closed or over today, here every campaign takes clips
    CFG["pages"] = {"a page to make": {"api": False, "made": False, "for": ["gorka-studio-stylit-ai", "studio-organic"]}, **CFG["pages"]}        # whatever pages you have by now, two campaigns here share a missing one
    for n, other in enumerate(("boxabl", "inkitt-candyjar", "gorka-studio-stylit-ai")):
        db.put(c, "reels", {**{k: v for k, v in row.items() if k != "board"}, "board": "{}", "id": f"dry-{n}", "campaign": other, "token": f"{n}" * 12, "status": "approved"})
    CFG["hand_pages"] = ""                                                              # the mail to you is what gets checked here; Antigravity's list is in tests/test_way_out.py
    said = {x.split(":")[0]: x.split(": ", 1)[1] for x in publisher.queue(c)}
    assert "draft" in said[RID] or not (rules(camp).get("workflow") or {}).get("drafts_need_preapproval")
    assert "posting window" in said["dry-0"] or "allowed" in said["dry-0"], said["dry-0"]
    assert "by mail" in said["dry-1"] and "waits for a page" in said["dry-2"]
    queued = (STATE / "post_queue.json").read_text() + (STATE / "draft_queue.json").read_text()
    assert RID in queued and not any(str(Path.home()) in str(x["file"]) for x in json.loads((STATE / "draft_queue.json").read_text()) if x["id"] == RID)
    now = dt.datetime.now(dt.timezone.utc)
    ramp = lambda *days: publisher.allowed_today([{"platform": "instagram", "posted_at": (now - dt.timedelta(days=d + 0.1)).isoformat()} for d in days], 3, now)
    assert ramp() == (1, 0) and ramp(0, 1) == (1, 1) and ramp(1, 2, 3) == (2, 0) and ramp(*range(1, 8)) == (3, 0) and ramp(20, 21, 22) == (1, 0)
    big = outbox("hand:dry-1")
    assert 200_000 < len(bytes(big)) < 25_000_000 and "-phone.mp4" in next(big.iter_attachments()).get_filename()
    ask = next((DATA / "outbox").glob("page_gorka-studio-stylit-ai_*.eml"))
    m = email.message_from_bytes(ask.read_bytes(), policy=email.policy.default)
    db.put(c, "mails", {"key": ask.stem.replace("_", ":"), "at": db.now(), "subject": m["Subject"]})        # as if it had really been sent
    assert approval.apply(c, "owner@example.com", f"Re: {m['Subject']}", "@my.new.page\n\nOn Friday you wrote:\n> @x") == "gorka-studio-stylit-ai goes to @my.new.page"
    assert campaigns.page("studio-organic")["name"] == "my.new.page" and "by mail" in dict(x.split(": ", 1) for x in publisher.queue(c))["dry-2"]
    c.execute("DELETE FROM reels WHERE id LIKE 'dry-_'"); c.commit()
    ok("where it goes", "; ".join(f"{k}: {v}" for k, v in said.items()))

    # ---- a day later: shown to 180 people, 71 % left in three seconds
    db.put(c, "posts", {"url": "https://example.com/1", "reel": RID, "campaign": camp, "platform": "instagram", "posted_at": ago(25)})
    db.put(c, "reels", {"id": RID, "status": "posted"})
    A.import_metrics(c, metrics([{"url": "https://example.com/1", "views": 180, "extra": json.dumps({"skip_rate": 71, "avg_watch_ms": 2400})}]))
    found = A.review(c)
    assert [x["beat"] for x in found] == ["HOOK"], found
    w = json.loads(A.WEIGHTS.read_text())
    assert w["shapes"][b["shape"]] < 1 < w["pace"] and str(A.WEIGHTS).startswith(str(STATE))
    ok("low views explained", f"{found[0]['cause']} Weights now: {b['shape']} {w['shapes'][b['shape']]}, pace {w['pace']}")
    new = A.fix(c, use_llm=False, plan_only=True)[0]
    assert new["headline"] != b["headline"] and new["shape"] != b["shape"], new
    ok("second version planned", f"\"{b['headline']}\" becomes \"{new['headline']}\" ({new['shape']})")
    for x, beat in (({"views": 900, "hours": 25}, "OK"), ({"views": 90, "hours": 25, "skip": .3, "avg_watch_s": 6, "seconds": 30}, "MIDDLE"), ({"views": 40, "hours": 25, "skip": .3, "avg_watch_s": 18, "seconds": 30}, "REACH"), ({"views": 20, "hours": 5}, None)):
        assert (A.diagnose(x) or {}).get("beat") == beat, (x, beat)

    # ---- five weak reels after five good ones: the look they shared rests
    for n in range(10):
        db.put(c, "reels", {"id": f"r{n}", "campaign": "rotation", "status": "posted", "looks": ["woodcut", f"look{n}"], "changed": f"2026-01-{n + 10}"})
        db.put(c, "posts", {"url": f"https://example.com/r{n}", "reel": f"r{n}", "campaign": "rotation", "platform": "youtube", "posted_at": ago(300 - n * 24)})
    A.import_metrics(c, metrics([{"url": f"https://example.com/r{n}", "views": 1000 if n < 5 else 300, "hours_since_post": 30} for n in range(10)]))
    said = A.rotate(c, "rotation")
    assert "1000 to 300" in said and json.loads(A.WEIGHTS.read_text())["looks_off"] == ["woodcut"], said
    c.execute("DELETE FROM views WHERE url LIKE '%/r_'"); c.execute("DELETE FROM posts WHERE campaign='rotation'"); c.execute("DELETE FROM reels WHERE campaign='rotation'"); c.commit()
    ok("falling campaign", said)

    # ---- alarms
    for n in range(3):
        db.put(c, "posts", {"url": f"https://example.com/q{n}", "reel": f"q{n}", "campaign": camp, "platform": "instagram", "posted_at": ago(21 + n * 0.1)})
    db.put(c, "posts", {"url": "https://example.com/v", "reel": "v", "campaign": camp, "platform": "youtube", "posted_at": ago(40)})
    A.import_metrics(c, metrics([{"url": f"https://example.com/q{n}", "views": 12, "hours_since_post": 21} for n in range(3)] + [{"url": "https://example.com/v", "views": 31000, "hours_since_post": 40}]))
    assert A.quiet_accounts(c) == ["instagram"] and A.quiet_accounts(c) == []
    A.viral(c); outbox("viral:https://example.com/v"); outbox("quiet:instagram:https://example.com/q0")
    ok("alarms", "a quiet account rests 72 h, a viral reel is reported")

    # ---- the loop itself: a job that breaks
    def broken(_c):
        raise ValueError("made to fail")
    import llm
    supervisor.JOBS["broken"], real, llm.ask = broken, llm.ask, lambda *a, **k: {"text": "sample suggestion"}
    try:
        assert [supervisor.run(c, "broken") for _ in range(3)] == [False] * 3
    finally:
        llm.ask = real; del supervisor.JOBS["broken"]
    every = {**CFG["every_minutes"], "broken": 60}
    assert not supervisor.due(c, "broken", every) and supervisor.due(c, "make", every) and [supervisor.wait_minutes("broken", n, every) for n in (0, 1, 4, 20)] == [60, 2, 16, 720]
    outbox(f"incident:broken:{dt.date.today()}")
    assert "made to fail" in next((DATA / "incidents").glob("*_broken.md")).read_text()
    ok("a failing job", "tried again later with longer pauses, reported with a file, code untouched")

    # ---- no material left: the next video from the brief comes over, one that asks for a sign-in is skipped and noted
    camp2, links = next((x["campaign"], n) for x in campaigns.shortlist(c) if len(n := campaigns.brief_links(x["campaign"])) > 1)
    calls = []

    def download(url, out, **_k):
        if url == links[0]:
            return "the site asks for a sign-in"
        out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(b"video")

    def make(_c, name, _n):
        calls.append(name)
        if len(calls) == 1:
            raise LookupError("no source video")
        return [{"id": "new", "headline": "from the new video", "seconds": 20, "gate": 90}]
    real = campaigns.S.download, CM.make, campaigns.fetch, campaigns.active, CFG["max_builds_per_day"]
    campaigns.S.download = download
    try:
        assert campaigns.fetch(camp2, DATA / "fetched") == campaigns.S.video_id(links[1]) + ".mp4" and links[0] in json.loads((DATA / "source_links.json").read_text())
        CM.make, campaigns.fetch, campaigns.active, CFG["max_builds_per_day"] = make, lambda _n: "new.mp4", lambda _c: ["some-campaign"], 99
        assert supervisor.job_make(c).startswith("new: from the new video") and calls == ["some-campaign"] * 2
        def busy(cc, name, n):                                                   # no free model answers for the first campaign: the second gets its reel, no mail goes out
            if name == "asleep":
                raise ConnectionError("no free model answered")
            return make(cc, name, n)
        CM.make, campaigns.active = busy, lambda _c: ["asleep", "some-campaign"]
        assert supervisor.job_make(c).startswith("new:") and not db.rows(c, "SELECT key FROM mails WHERE key LIKE 'empty:asleep%'")
        campaigns.active = lambda _c: ["asleep"]
        try:
            supervisor.job_make(c)
            raise AssertionError("a silent model must be tried again later")
        except ConnectionError:
            pass
    finally:
        campaigns.S.download, CM.make, campaigns.fetch, campaigns.active, CFG["max_builds_per_day"] = real
    assert campaigns.mode("just-joined") == "dialogue" and campaigns.mode("boxabl") == "clip"
    ok("a campaign that ran out of video", f"the next one of {len(links)} links in the {camp2} brief is fetched, then the reel is made")

    # ---- a campaign without video or scripts: a finished joke, five words of it from the brief
    import spec_gen
    from core import script_writer as SW
    about = "Splitly splits a restaurant bill. It shows what each person owes in seconds. Creators get scripts on Discord."
    fill = {"task": "split the dinner bill", "old": "did the math on a napkin", "object": "a napkin", "fail": "paid for seven people", "wow": "shows what each person owes"}
    wrong = [fill | x for x in ({"wow": "saves everyone money"}, {"object": "a calculator"}, {"old": "do the math on a napkin"}, {"task": "splitting the bill"}, {"fail": "lost 300 dollars"}, {"old": "did your math on a napkin"}, {"task": "cook an egg"}, {"wow": None}, {"wow": "gives creators scripts on Discord"})]
    assert not SW.blanks_wrong(fill, about) and all(SW.blanks_wrong(x, about) for x in wrong)
    old, bank = (SW.rules, SA.ask), SW.BANK["_any_product"]
    jokes = bank["skits"]
    SW.rules, SA.ask = lambda _n: {"creator": {"name": "Splitly (bill app)", "about": about}}, lambda _p: {"scenes": [wrong[0], fill]}
    try:
        for j in jokes:
            bank["skits"] = [j]
            b, spec = SW.board("just-joined", c)
            assert b["said"].count("Splitly") and "{" not in b["said"] + spec["headline"] + b["caption"] + " ".join(spec["scenes"][0]["lines"]) and "shows what each person owes" in b["note"]
            assert not spec_gen.skit_errors({"lines": spec["lines"], "headline": spec["headline"], "caption": b["caption"]}, {"say": "Splitly"}), j["id"]
            assert not spec_gen.B.validate({**spec, "_dir": str(DATA)})[2], j["id"]
    finally:
        (SW.rules, SA.ask), bank["skits"] = old, jokes
    ok("a campaign without video", f"{len(jokes)} finished jokes take the product's words from its brief; {len(wrong)} wrong fills are refused")

    # ---- the campaign site decides what can be picked, and its numbers cover every page
    cid = {n: campaigns.key_of(rules(n)["campaign"]) for n in ("boxabl", "gorka-studio-stylit-ai")}
    fact = {"brand": "", "budget": 5000.0, "spent": 1000.0, "open": True, "almost_full": False, "people": 3, "approved_clips": 50, "views": 500000, "pay": {"youtube": [2.0, 2.0, 100.0]}, "draft_first": False, "rules": ""}
    site = {cid["boxabl"]: {**fact, "name": "Boxabl", "rules": "Tag us. 40%+ T1 AUDIENCE (US,UK)"}, cid["gorka-studio-stylit-ai"]: {**fact, "name": "Stylit"}}
    put = lambda f, x: f.write_text(json.dumps(x))
    put(STATE / "campaigns" / "joined.json", {"read": db.now(), "campaigns": site})
    more = {**fact, "apply": False, "topics": ["podcast"], "rules": "Clip the best talks. More here."}
    put(STATE / "campaigns" / "open.json", {"read": db.now(), "campaigns": {"good": {**more, "name": "A podcast"}, "late": {**more, "name": "A slow one", "pay": {"youtube": [1.0, 10.0, 100.0]}}, "song": {**more, "name": "A Song Sound Pool"}, "tiktok": {**more, "name": "B", "pay": {"tiktok": [9.0, 1.0, 9.0]}}, "toys": {**more, "name": "E", "rules": "Unboxings and memes"}, "words": {**more, "name": "F", "rules": "Gana dinero con clips"},
                                                                            "empty": {**more, "name": "C", "spent": 4900.0}, "asks": {**more, "name": "D", "apply": True}, cid["boxabl"]: {**more, "name": "Boxabl"}}})
    put(STATE / "audience.json", [{"youtube": {"India": 37.3, "United States": 19.6, "Canada": 3.0}}])
    ls = {x["campaign"]: x for x in campaigns.shortlist(c)}
    assert ls["boxabl"]["ready"] and "about 23%" in ls["boxabl"]["warn"][0] and ls["boxabl"]["rate"] == 2 and ls["boxabl"]["left"] == 4000 and "pays from 1,000 views" in ls["boxabl"]["earns"], ls["boxabl"]
    assert not ls["parrot-finance"]["can_pick"] and "to come back" in ls["parrot-finance"]["need"][0], ls["parrot-finance"]
    best = campaigns.to_join()
    assert [x["title"] for x in best] == ["A podcast", "A slow one"] and best[0]["about"] == "Clip the best talks." and "scalemindsetdaily" in best[0]["where"], best
    real = campaigns.rules
    campaigns.rules = lambda n: {"campaign": {"topics": ["business" if n == "later" else "fashion"]}} if n in ("later", "odd") else real(n)
    assert campaigns.page("later")["name"] == "scalemindsetdaily" and campaigns.page("later")["api"] and not campaigns.page("odd")["made"]
    campaigns.rules = real
    one = lambda page, n, views, status="pending": {"url": f"https://example.com/{page}{n}", "page": page, "platform": "instagram", "campaign": "Old", "title": f"{page} {n}", "posted_at": ago(30 + n), "seconds": 20, "views": views, "views_to_pay": 1000, "status": status, "reason": ""}
    put(DATA / "cr_posts.json", {"read": db.now(), "posts": [one("new", n, 0) for n in range(3)] + [one("known", n, 900) for n in range(3)] + [one("known", 9, 1200, "rejected")]})
    said = "\n".join(A.site_lines()); A.refused(c); A.refused(c)
    assert "7 posts, 0 accepted, 1 refused, 6 waiting. 0 of the waiting ones have" in said and "closest: 900 of 1,000" in said and "3 with none at all" in said and "instagram @new" in said and "@known" not in said, said
    outbox("refused:https://example.com/known9")
    ok("the campaign site's own numbers", "closed, over and unsuitable campaigns drop out, a missing audience is said, pages nobody is shown are named")

    # ---- the other mails
    assert auth_vault.check(c) and approval.ask_pick(c) == "file" and approval.ask_pick(c) == "again" and A.digest(c) == "file"
    text = outbox(f"digest:{dt.date.today()}").get_body(("plain",)).get_content()
    assert "WAITING FOR YOUR YES" in text and "leave within 3 seconds" in text and "Shown to almost nobody" in text
    pick = next(iter((DATA / "outbox").glob("pick_*.eml")))
    m = email.message_from_bytes(pick.read_bytes(), policy=email.policy.default)
    db.put(c, "mails", {"key": pick.stem.replace("_", ":"), "at": db.now(), "subject": m["Subject"]})       # as if it had really been sent
    assert approval.apply(c, "owner@example.com", f"Re: {m['Subject']}", "gorka-studio-stylit-ai") == "picked gorka-studio-stylit-ai" and campaigns.active(c) == ["gorka-studio-stylit-ai"]
    assert "A podcast" in m.get_body(("plain",)).get_content() and "https://contentrewards.com/c/campaigns/good" in m.get_body(("html",)).get_content()
    for x in campaigns.shortlist(c):
        if x["campaign"] != "boxabl":
            db.put(c, "mails", {"key": f"seen:{x['campaign']}", "at": db.now(), "subject": ""})
    kb = pick.stat().st_size // 1024
    pick.unlink(); assert approval.ask_pick(c) == "file" and any("New campaign: Boxabl" in str(email.message_from_bytes(f.read_bytes(), policy=email.policy.default)["Subject"]) for f in (DATA / "outbox").glob("pick_*.eml"))
    site[cid["gorka-studio-stylit-ai"]]["open"] = False; put(STATE / "campaigns" / "joined.json", {"read": db.now(), "campaigns": site})
    for f in (DATA / "outbox").glob("pick_*.eml"):
        f.unlink()
    assert approval.ask_pick(c) == "file" and any("Stylit AI Outfit App is closed for now" in str(email.message_from_bytes(f.read_bytes(), policy=email.policy.default)["Subject"]) for f in (DATA / "outbox").glob("pick_*.eml")) and campaigns.active(c) == ["boxabl"]
    ok("daily report, campaign list and login check", f"{len(list((DATA / 'outbox').glob('*.eml')))} mails written, none sent ({kb} KB campaign mail); a new campaign is mailed at once")


if __name__ == "__main__":
    sys.exit(main())
