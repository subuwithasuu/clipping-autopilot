"""From your yes to the link on Content Rewards, on copies in a temporary folder. Proves: nothing leaves while your switch is off, not from the server either; the server never takes
a reel of the loop; a posted reel's link is sent at once and again while there is time; you get a mail if it does not arrive; links you mail back are sent for you, and what you
post by hand on another page takes no room on the main one; the mails say where a reel goes; the YouTube copy is never uploaded twice, carries the YouTube name of the brand and goes only where the campaign and the approved draft allow it. No account, no network.
Run: ~/lemo-opuscar/.venv/bin/python tests/test_way_out.py"""
import contextlib
import csv
import datetime as dt
import email
import email.policy
import imaplib
import io
import json
import os
import shutil
import smtplib
import sys
import tempfile
import types
from pathlib import Path

import yaml

ROOT, T = Path(__file__).resolve().parent.parent, Path(tempfile.mkdtemp())
os.environ |= {"CLIPPING_STATE": str(T / "state"), "CLIPPING_DATA": str(T / "data"), "OWNER_EMAIL": "owner@example.com"}
for k in ("SMTP_USER", "SMTP_PASS", "RESEND_API_KEY", "CR_STATE", "YT_REFRESH_TOKEN", "YT_STATE"):
    os.environ.pop(k, None)
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
import brain  # noqa: E402
import post_next as P  # noqa: E402
import supervisor  # noqa: E402
import window  # noqa: E402
import youtube_backfill as Y  # noqa: E402
from core import analyst_loop as A, approval, auth_vault, db, mailer, publisher  # noqa: E402
from core.settings import CFG  # noqa: E402

(T / "state").mkdir(); shutil.copytree(ROOT / "config", T / "config")
for n in ("boxabl", "parrot-finance", "inkitt-candyjar", "pokemon-clipping", "_growth"):
    (T / "campaigns" / n).mkdir(parents=True)
    if (ROOT / "campaigns" / n / "rules.yaml").exists():
        shutil.copy(ROOT / "campaigns" / n / "rules.yaml", T / "campaigns" / n)
brain.F = T / "state" / "brain.json"                      # post_next writes its diary there, not in the real one
P.ROOT = Y.ROOT = publisher.ROOT = T; P.STATE = Y.STATE = approval.campaigns.STATE = T / "state"
Y.time = types.SimpleNamespace(sleep=lambda _s: None)
read = lambda f: json.loads((T / "state" / f).read_text()) if (T / "state" / f).exists() else []
write = lambda f, x: (T / "state" / f).write_text(json.dumps(x))
now = lambda: dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
clip = lambda i, status, camp="boxabl", **k: {"id": i, "campaign": camp, "file": "clip.mp4", "caption": f"{i} caption", "hook": i, "status": status, "created": "2026-12-26 10:00:00", **k}
(T / "clip.mp4").write_bytes(b"video")


def switch(on: bool, **more) -> None:
    (T / "config" / "autopilot.yaml").write_text("".join(f"{k}: {str(v).lower()}\n" for k, v in {"posting": on, **more}.items()))


def post_next(*flags) -> dict:
    out, sys.argv = io.StringIO(), ["post_next.py", "--force", *flags]
    with contextlib.redirect_stdout(out):
        P.main()
    return json.loads(out.getvalue().strip().splitlines()[-1])


def main():
    publisher.CFG["hand_pages"] = ""                       # first without Antigravity: everything comes to you by mail
    sent, ran, site, read_answers, incident = [], [], {"takes": True}, approval.read_answers, supervisor.incident
    P.post_meta = lambda item: sent.append(item["id"]) or {"instagram": f"https://www.instagram.com/reel/{item['id']}/", "facebook": f"https://www.facebook.com/reel/{item['id']}/"}

    # 1. the switch, and who may take what
    write("post_queue.json", [clip("server", "approved"), clip("ours", "mac_approved", mac=True)])
    write("growth_queue.json", [{"id": "own", "status": "ready", "file": "x", "uploaded": True, "caption": "c", "hook": "h"}])
    switch(False)
    assert post_next("--dry-run") == {"would_post": "own", "campaign": "_growth"} and "nothing_due" in post_next("--dry-run", "--mac")
    switch(True)
    assert post_next("--dry-run")["would_post"] == "server" and post_next("--dry-run", "--mac")["would_post"] == "ours"
    write("post_queue.json", [clip("ours", "mac_approved", mac=True), clip("half", "posted", mac=True, posted_at=now(), links={"instagram": "https://www.instagram.com/reel/half/"})]); write("growth_queue.json", [])
    assert "nothing_due" in post_next() and not sent, sent                              # the server: neither our new reel nor the missing half of a posted one
    print("ok  switch off: only your own growth reels go out. The server never takes a reel of the loop")

    # 2. posted, then the link at once
    def run(cmd, **_k):
        name, args = Path(cmd[1]).name if len(cmd) > 1 else "", [str(x) for x in cmd[2:]]
        if cmd[0] == "pgrep":
            return types.SimpleNamespace(returncode=1)
        ran.append(" ".join([name, *args])[:40])
        out = ""
        if name == "post_next.py":
            out = json.dumps(post_next(*args))
        elif name == "cr_helper.py" and args == ["submit"]:
            q = read("submit_queue.json")
            for x in q:
                if x["status"] in ("pending", "urgent"):
                    x["status"] = {True: "done", False: "urgent"}.get(site["takes"], "expired"); x["submitted"] = {} if site["takes"] else {"instagram": "error: LOGIN"}
            write("submit_queue.json", q)
        elif name == "cr_helper.py" and args == ["drafts"]:
            q = read("draft_queue.json"); [x.update({"status": "mac_pending"} if site["takes"] else {"error": "no upload button"}) for x in q]; write("draft_queue.json", q)
        elif name == "youtube_upload.py":
            uploads.append(args); out = f"https://youtube.com/shorts/{Path(args[0]).stem[:3]}AAAAAAAA"
        return types.SimpleNamespace(returncode=0, stdout=out, stderr="")
    publisher.subprocess = types.SimpleNamespace(run=run)
    publisher.phone_copy = lambda video, *_a: video
    reel = lambda i, camp, status="approved": db.put(c, "reels", {"id": i, "campaign": camp, "status": status, "token": (i.encode().hex() * 12)[:12], "video": str(T / "clip.mp4"), "headline": i, "caption": f"{i} caption", "shape": "WARNING", "source": "s", "t_in": 1, "t_out": 9,
                                                              "seconds": 8, "clean": "", "changed": db.now(), "created": db.now()})
    c = db.open_db(); write("post_queue.json", [])
    reel("one", "boxabl"); switch(False)
    supervisor.job_post(c)
    assert ran == [] and read("post_queue.json")[0]["status"] == "mac_approved", (ran, read("post_queue.json"))
    switch(True); said = supervisor.job_post(c)
    assert ran == ["post_next.py --mac", "cr_helper.py submit"] and sent == ["one"] and '"links"' in said, (ran, sent, said)
    assert read("submit_queue.json")[0]["status"] == "done" and db.rows(c, "SELECT status FROM reels")[0]["status"] == "posted"
    ran.clear(); supervisor.job_post(c)
    assert ran == ["post_next.py --mac"] and sent == ["one"], ran                       # nothing waits: no browser is opened, nothing goes out twice
    print("ok  one reel out, its link right behind it, and never twice")

    # 3. a link that does not arrive: a mail while there is time, and another try on the next round
    site["takes"] = False; ran.clear()
    write("submit_queue.json", [{"id": "late", "campaign": "boxabl", "hook": "Late one", "caption": "x", "links": {"instagram": "https://www.instagram.com/reel/late/"}, "posted_at": now(), "status": "pending"}])
    supervisor.job_post(c); supervisor.job_post(c)
    m = [email.message_from_bytes(f.read_bytes(), policy=email.policy.default) for f in (T / "data" / "outbox").glob("*.eml")]
    text = m[0].get_body(("plain",)).get_content()
    assert ran.count("cr_helper.py submit") == 2 and len(m) == 1 and "https://www.instagram.com/reel/late/" in text and "contentrewards.com" in text, (ran, len(m))
    site["takes"] = True; supervisor.job_post(c)
    assert read("submit_queue.json")[0]["status"] == "done"
    site["takes"] = "too late"; q = read("submit_queue.json"); write("submit_queue.json", [{**q[0], "id": "slept", "status": "pending", "posted_at": "2026-12-26T00:00:00Z"}])
    said = supervisor.job_post(c); m = email.message_from_bytes((T / "data" / "outbox" / "link_slept.eml").read_bytes(), policy=email.policy.default)
    assert "is on Content Rewards" not in said and "too late" in m["Subject"].lower(), (said, m["Subject"])
    site["takes"] = True
    print("ok  a link that did not arrive is mailed to you once and tried again")

    # 4. a page the loop cannot reach: you post, answer with the link, the rest goes by itself
    ran.clear(); reel("hand", "inkitt-candyjar"); publisher.queue(c)
    m = next(email.message_from_bytes(f.read_bytes(), policy=email.policy.default) for f in (T / "data" / "outbox").glob("hand_*.eml"))
    text = m.get_body(("plain",)).get_content()
    assert "answer this mail with the link" in text.lower() and "Then submit the link" not in text and "YouTube" not in text, text       # this campaign pays on Instagram only
    approval.read_answers = lambda cc: [approval.apply(cc, "owner@example.com", f"Re: {m['Subject']}", "https://www.instagram.com/reel/byhand/")]
    said = supervisor.job_mail(c)
    x = read("submit_queue.json")[-1]
    assert ran == ["cr_helper.py submit"] and x["links"] == {"instagram": "https://www.instagram.com/reel/byhand"} and x["caption"] == "hand caption" and x["status"] == "done" and "hand posted" in said, (ran, x)
    assert P.posts_today(dt.datetime.now(dt.timezone.utc))[0] == 1                       # "one" went out on the main page. Yours was on another page and takes no room here
    ran.clear(); reel("both", "pokemon-clipping"); publisher.queue(c)
    m = next(email.message_from_bytes(f.read_bytes(), policy=email.policy.default) for f in (T / "data" / "outbox").glob("hand_both*.eml"))
    assert "YouTube channel pokepricedailyhq" in m.get_body(("plain",)).get_content(); approval.read_answers = lambda cc: [approval.apply(cc, "owner@example.com", f"Re: {m['Subject']}", "https://www.instagram.com/reel/b1/ and https://youtube.com/shorts/b2b2b2b2b2b")]
    supervisor.job_mail(c); x = read("submit_queue.json")[-1]
    assert x["links"] == {"instagram": "https://www.instagram.com/reel/b1", "youtube": "https://youtube.com/shorts/b2b2b2b2b2b"} and x["status"] == "done" and len(db.rows(c, "SELECT url FROM posts WHERE reel='both'")) == 2, x
    q = read("post_queue.json"); reel("two", "boxabl"); said = publisher.queue(c, dry=True)
    assert said == ["two: waits, 1 posted in 24 h and 1 allowed"], said                  # the main page has one post today and may have one while it is new: yours do not count
    db.put(c, "reels", {"id": "two", "status": "posted"})
    w = approval.where_next
    assert "next US" in w("boxabl") and "by mail" in w("pokemon-clipping") and "@pokepricedaily.hq" in w("pokemon-clipping") and "draft" in w("parrot-finance") and "@pitchroomdaily" in w("parrot-finance"), w("parrot-finance")
    assert not any("switched off" in w(x) for x in ("boxabl", "parrot-finance"))
    switch(False)
    assert "switched off" in w("boxabl") and "switched off" in w("parrot-finance") and "switched off" not in w("pokemon-clipping"), w("boxabl")   # you post that one yourself
    ran.clear(); reel("hand2", "inkitt-candyjar"); publisher.queue(c)
    m = next(email.message_from_bytes(f.read_bytes(), policy=email.policy.default) for f in (T / "data" / "outbox").glob("hand_hand2*.eml"))
    assert "submit the link on Content Rewards within 30 minutes" in m.get_body(("plain",)).get_content()
    supervisor.job_mail(c)
    assert ran == [], ran                                                                # switch off: you do it, as the mail says
    print("ok  links you mail back are submitted for you, and take no room on the main page")

    # a campaign that takes no clips today: your yes waits, and you are not asked for such a reel
    K = approval.campaigns; key = lambda n: K.key_of(K.rules(n)["campaign"]); (T / "state" / "campaigns").mkdir()
    joined = lambda **is_open: write("campaigns/joined.json", {"read": db.now(), "campaigns": {key(n.replace("_", "-")): {"open": o} for n, o in is_open.items()}})
    joined(boxabl=True, pokemon_clipping=False)                                          # CandyJar is not in the list any more: over
    reel("shut", "pokemon-clipping"); reel("over", "inkitt-candyjar"); reel("ask-shut", "pokemon-clipping", "waiting"); reel("ask-open", "boxabl", "waiting")
    said = publisher.queue(c)
    assert len(said) == 2 and all("waits for" in x for x in said) and {r["status"] for r in db.rows(c, "SELECT status FROM reels WHERE id IN ('shut', 'over')")} == {"approved"}, said
    assert [i for i, _ in approval.ask(c)] == ["ask-open"]
    page = supervisor.status(c)
    assert "MAIL" in page and "--setup" in page and "POSTING" in page and "switched off" in page and "--yes ask-open" in page and "--yes ask-shut" not in page, page
    joined(boxabl=True, pokemon_clipping=True)
    assert [x for x in publisher.queue(c) if "by mail" in x] == ["shut: to you by mail, for @pokepricedaily.hq"] and [i for i, _ in approval.ask(c) if i == "ask-shut"] == ["ask-shut"]
    (T / "state" / "campaigns" / "joined.json").unlink(); c.execute("UPDATE reels SET status='rejected' WHERE status IN ('waiting', 'approved')"); c.commit()
    print("ok  a reel of a closed campaign waits, you are not asked for it, and the status page says what is off")

    # 5. the brand sees it first
    ran.clear(); reel("draft", "parrot-finance"); switch(False); publisher.queue(c)
    assert read("draft_queue.json")[0]["status"] == "mac_ready" and read("draft_queue.json")[0]["pages"] == ["pitchroomdaily", "pitchroomdaily-d7h"]        # the brand is asked for the YouTube channel too
    assert publisher.entry({**db.rows(c, "SELECT * FROM reels WHERE id='one'")[0]}, "x")["pages"] == ["scalemindsetdaily", "scale-mindset-daily"]
    window.inside = lambda *_a: True
    assert supervisor.JOBS["drafts"](c) == "" and ran == []
    switch(True); window.inside = lambda *_a: False
    assert supervisor.JOBS["drafts"](c) == "" and ran == []                              # outside the hours you allowed for the browser
    window.inside = lambda *_a: True; site["takes"] = False
    told = []; supervisor.incident = lambda _c, job, _e: told.append(job)
    assert [supervisor.run(c, "drafts") for _ in range(3)] == [False] * 3 and told == ["drafts"]        # tried again later, the third failure in a row is mailed
    assert "no upload button" in db.rows(c, "SELECT error FROM runs WHERE job='drafts'")[0]["error"]
    q = read("draft_queue.json"); q[0].pop("error"); write("draft_queue.json", q); site["takes"] = True
    assert supervisor.run(c, "drafts") and read("draft_queue.json")[0]["status"] == "mac_pending" and set(ran) == {"cr_helper.py drafts"}
    assert set(supervisor.JOBS) == set(CFG["every_minutes"])
    print("ok  drafts go to the brand from this Mac, in your hours, and a failing upload is reported")

    # 6. the YouTube copy
    uploads = []; ran.clear(); Y.subprocess = types.SimpleNamespace(run=run); write("submit_queue.json", [])
    r = yaml.safe_load((T / "campaigns" / "boxabl" / "rules.yaml").read_text()); r["clip"]["youtube_mentions"] = ["@boxabl_tube"]; (T / "campaigns" / "boxabl" / "rules.yaml").write_text(yaml.safe_dump(r))
    (T / "campaigns" / "no-tube").mkdir(); (T / "campaigns" / "no-tube" / "rules.yaml").write_text("platforms_allowed: [Instagram]\n")
    out = lambda i, camp="boxabl", **k: clip(i, "posted", camp, posted_at=now(), links={"instagram": "i"}, **k) | {"caption": "A line. @boxabl"}
    write("post_queue.json", [out("yes", accounts=["instagram", "youtube"]), out("instagram-only", accounts=["instagram"]), out("no-youtube", "no-tube"), out("another-page", "pokemon-clipping"), out("plain")])
    (T / "work" / "release").mkdir(parents=True)
    for i in ("yes", "instagram-only", "no-youtube", "another-page", "plain"):
        (T / "work" / "release" / f"{i}.mp4").write_bytes(b"video")
    one = lambda plat, n, views: {"url": f"{plat}{n}", "page": "p", "platform": plat, "campaign": "C", "title": "t", "posted_at": "2026-12-20T10:00:00Z", "seconds": 20, "views": views, "views_to_pay": 1000, "status": "pending", "reason": ""}
    (T / "data" / "cr_posts.json").write_text(json.dumps({"read": now(), "posts": [one("youtube", n, 40) for n in range(3)] + [one("instagram", n, 1) for n in range(3)]}))
    switch(True, youtube_studio_upload=False); sys.argv = ["youtube_backfill.py"]; Y.main(); assert uploads == [] and "youtube_studio_upload" in "\n".join(A.site_lines())
    switch(True, youtube_studio_upload=True); Y.main(); assert "youtube_studio_upload" not in "\n".join(A.site_lines())
    assert [Path(u[0]).stem for u in uploads] == ["yes", "plain"] and uploads[0][2] == "A line. @boxabl_tube", uploads
    assert [x["id"] for x in read("submit_queue.json")] == ["yes_yt", "plain_yt"] and ran.count("cr_helper.py submit") == 2
    assert [r["platform"] for r in csv.DictReader(open(T / "campaigns" / "boxabl" / "posted.csv"))][-1] == "youtube"
    uploads.clear(); write("post_queue.json", [out("published-unseen", yt_tries=1)]); write("submit_queue.json", [])     # it went public the last time, only its link was missed
    (T / "work" / "release" / "published-unseen.mp4").write_bytes(b"video"); (T / "campaigns" / "boxabl" / "posted.csv").unlink(); (T / "campaigns" / "boxabl" / "posted.csv").write_text(",".join(Y.FIELDS) + "\n")
    Y.on_channel = lambda title: "https://youtube.com/shorts/UNSEENUNSEE" if title == "A line. @boxabl_tube" else ""
    Y.main()
    assert uploads == [] and read("submit_queue.json")[0]["links"] == {"youtube": "https://youtube.com/shorts/UNSEENUNSEE"}, uploads
    print("ok  YouTube gets its copy once, with the brand's YouTube name, only where the campaign and the brand's yes cover YouTube")

    # 7. the mail login
    logins, refuse = [], False
    class Post:
        def __init__(self, *_a, **_k): pass
        def __enter__(self): return self
        def __exit__(self, *_a): pass
        def login(self, user, password):
            logins.append(password)
            if refuse:
                raise smtplib.SMTPAuthenticationError(535, b"no")
        def send_message(self, _m): pass
        def select(self, *_a, **_k): pass
        def search(self, *_a): return "OK", [b""]
    smtplib.SMTP_SSL = imaplib.IMAP4_SSL = Post
    assert "--setup" in supervisor.status(c)
    assert mailer.send(c, "hello", "Hello", "text") == "file" and (mailer.OUTBOX / "hello.eml").exists()
    os.environ |= {"SMTP_USER": "owner@example.com", "SMTP_PASS": "abcd\u00a0efgh ijkl mnop"}             # as copied from Google's page
    assert mailer.send(c, "hello", "Hello", "text") == "sent" and "MAIL     on" in supervisor.status(c)
    assert not (mailer.OUTBOX / "hello.eml").exists()                                                      # else the alert "no mail login" would stay
    db.put(c, "reels", {"id": "w", "campaign": "boxabl", "status": "waiting", "token": "f" * 12, "headline": "w", "created": db.now()})
    was = approval.campaigns.shut; approval.campaigns.shut = lambda name: "the brand" if name == "boxabl" else ""
    old = mailer.OUTBOX / "ask_w.eml"; old.write_text("x"); approval.ask(c); approval.campaigns.shut = was
    assert not old.exists() and not db.rows(c, "SELECT key FROM mails WHERE key='ask:w'")                 # closed: not asked, and no file that looks like a mail nobody could send
    read_answers(c)
    assert len(logins) == 3 and set(logins) == {"abcdefghijklmnop"}, logins
    refuse = True
    assert "Google refused" in supervisor.status(c) and any(x["id"] == "mail" and "refused" in x["title"] for x in auth_vault.problems(c))
    sys.modules["llm"] = types.SimpleNamespace(ask=lambda *_a, **_k: {"text": ""})
    supervisor.incident = incident; supervisor.JOBS["note"] = lambda cc: [mailer.alert(cc, "note", "A note", ["text"]), 1 / 0]             # a refused mail alone no longer stops a job (test_dead_mail.py)
    assert [supervisor.run(c, "note") for _ in range(4)] == [False] * 4 and list((T / "data" / "incidents").glob("*_note.md"))   # goes on although the alarm mail fails too
    print("ok  mail: Google's password works with its spaces, a refused one is said at once and does not stop the loop")
    row = lambda n, day, page="pokepricedaily.hq": {"page": page, "platform": "instagram", "url": f"https://www.instagram.com/reel/Dh{n}/", "posted_at": f"2026-12-{day}T05:00:00.000Z"}
    approval.campaigns.DATA, approval.campaigns.ROOT = T / "data", T
    f, log = T / "data" / "cr_posts.json", T / "campaigns" / "pokemon-clipping" / "posted.csv"
    log.parent.mkdir(parents=True, exist_ok=True); log.write_text("platform,url,posted_at\ninstagram,https://www.instagram.com/reel/Dh9/,2026-12-26T05:00:00Z\n")
    f.write_text(json.dumps({"read": "2026-12-26T12:00+00:00", "posts": [row(1, 20), row(2, 25), row(9, 26), row(3, 26, "elsewhere")]}))
    assert not approval.campaigns.other_poster("pokemon-clipping")                  # one of theirs in two days: older, our own and other pages' reels do not count
    f.write_text(json.dumps({"read": "2026-12-26T12:00+00:00", "posts": [row(1, 25), row(2, 26)]}))
    assert "@pokepricedaily.hq: 2 reels" in approval.campaigns.other_poster("pokemon-clipping")
    print("ok  a page that another app already fills is said before you pick it")
    refuse = False; approval.campaigns.STATE = T / "state"; publisher.DATA = T / "data"; publisher.CFG["hand_pages"] = "antigravity"; todo = T / "data" / "to_post.md"
    mails = lambda: {r["key"] for r in db.rows(c, "SELECT key FROM mails")} | {x.stem.replace("_", ":", 1) for x in mailer.OUTBOX.glob("*.eml")}
    reel("ag", "pokemon-clipping"); reel("slow", "pokemon-clipping"); said = publisher.queue(c); page = todo.read_text()
    assert [x for x in said if "Antigravity" in x] == ["ag: on Antigravity's list, for @pokepricedaily.hq", "slow: on Antigravity's list, for @pokepricedaily.hq"], said
    assert all(x in page for x in ("@pokepricedaily.hq", "pokepricedailyhq", "--posted ag", str(T / "clip.mp4"))) and "hand:ag" not in mails() and not approval.campaigns.other_poster("pokemon-clipping"), page
    assert "2 links" in approval.posted(c, "ag", ["https://www.instagram.com/pokepricedaily.hq/reel/DhcxVxCsoXs/", "https://youtube.com/shorts/3Lxo4M2cq4w"]) and "--posted ag" not in todo.read_text()
    assert db.rows(c, "SELECT status FROM reels WHERE id='ag'")[0]["status"] == "posted" and "DhcxVxCsoXs" in (T / "campaigns" / "pokemon-clipping" / "posted.csv").read_text()
    assert not approval.posted(c, "slow", ["https://example.com/x"]) and not approval.posted(c, "nobody", ["https://youtu.be/3Lxo4M2cq4w"])
    c.execute("UPDATE mails SET at='2026-12-01T00:00:00+00:00' WHERE key='given:slow'"); publisher.sync(c)
    assert "hand:slow" in mails() and "--posted slow" not in todo.read_text()                              # a day without a post: it comes to you instead
    print("ok  Antigravity gets the approved reels of its pages, and what it does not post in a day comes to you")
    new = {"pay": {"youtube": [3.0, 6.0, 210.0]}, "approved_clips": 0, "views": 0, "spent": 0.0}
    assert approval.campaigns.earns(new) == "a clip pays from 2,000 views"                                  # nobody was accepted yet (Psyopanime), or a fixed sum per post (Superstore)
    assert approval.campaigns.earns({**new, "pay": {}, "flat": {"youtube": 10.0}}) == "$10.00 per accepted post"
    ran, jobs = [], supervisor.JOBS; supervisor.JOBS = {"note": lambda cc: ran.append(1) or ""}
    db.put(c, "runs", {"job": "note", "last_try": db.now(), "fails": 10})
    supervisor.loop(c, {"note": 10}, once=True); supervisor.JOBS = jobs
    assert ran == [1]                                                                                       # started again after a repair: a job that failed ten times does not wait twelve more hours
    assert not supervisor.renewed(supervisor.newest()) and supervisor.renewed(1.0, wait=0) and not supervisor.renewed(1.0, wait=0, check="import no_such_module")
    print("ok  the loop starts again when its code was repaired, and stays on the old code when the new one is broken")
    from core import clip_miner as CM
    K, heard, real = approval.campaigns, [], (CM.SA.moments, CM.CLIP.cache_file)
    films = [T / "data" / f"film{n}.mp4" for n in range(12)]; [x.write_bytes(b"") for x in films]
    K.sources, K.words_file, CM.SA.moments = lambda _n: films, lambda _s: None, lambda s, *_a: heard.append(s) or []
    CM.CLIP.cache_file = lambda s: T / "data" / (f"{s.stem}.heard")
    CM.seconds = lambda _s: 60.0; CM.pool(c, "pokemon-clipping"); assert len(heard) == 5, heard              # short clips: five minutes of them per round
    heard.clear(); CM.seconds = lambda _s: 3600.0; CM.pool(c, "pokemon-clipping"); assert len(heard) == 2     # long talks: two at the start, then one per round
    (T / "data" / "film0.heard").write_text(""); heard.clear(); CM.pool(c, "pokemon-clipping"); assert heard == films[:2]
    K.active, K.fetch, CM.make = lambda _c: ["pokemon-clipping"], lambda _n: False, lambda *_a: []
    c.execute("DELETE FROM reels"); supervisor.job_make(c); assert not [k for k in mails() if k.startswith("empty:")]
    [(T / "data" / f"{x.stem}.heard").write_text("") for x in films]; supervisor.job_make(c); assert [k for k in mails() if k.startswith("empty:pokemon")]
    CM.SA.moments, CM.CLIP.cache_file = real
    print("ok  \"needs new material\" is only said when every video was heard")
    shutil.rmtree(T)
    print("PROVEN")


main()
