"""The Content Rewards pages, on a made-up site inside the browser. Proves: joined campaigns, posts and open campaigns are read exactly; your posts stay out of state/;
a draft is sent for every page of ours on the form (the YouTube channel has the same name as the Instagram page), once, and counts only when the site has it; it is recognised by its caption; an approved clip's link goes to its own draft and to no other; a newly joined campaign gets its rules, with the money from the site
and not from the model; the short page for visitors never replaces a good list. No account, no network. Run: .venv/bin/python tests/test_cr_pages.py"""
import datetime as dt
import json
import re
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import cr_helper as cr  # noqa: E402
import yaml  # noqa: E402

OLD, NEW, GONE = "aaaaaaaa-0000-0000-0000-000000000001", "bbbbbbbb-0000-0000-0000-000000000002", "cccccccc-0000-0000-0000-000000000003"
FOLDER = "https://drive.google.com/drive/folders/RAW"
D1, D2, D3 = "d1111111-0000-0000-0000-000000000001", "d2222222-0000-0000-0000-000000000002", "d3333333-0000-0000-0000-000000000003"


def campaign(i, name, **need):
    return {"id": i, "name": name + " ", "joined": True, "organization": {"name": "Brand"}, "metrics": {"budgetSpentCents": 123456, "creatorCount": 7, "approvedSubmissionCount": 3, "totalViews": 9000},
            "configuration": {"budget": 500000, "payoutModel": [{"platform": p, "rate": 150, "minPayout": 450, "maxPayout": 25000} for p in ("instagram", "youtube")], "requirement": need,
                              "content": {"guidelines": "Tag @brand. 40%+ T1 AUDIENCE", "contentCategories": [{"id": "business", "name": "Business"}]}, "referenceMaterial": [{"type": "brandAsset", "url": u} for u in ("https://www.youtube.com/watch?v=abcdefghijk", FOLDER)]}}


def post(n, status="pending"):
    return {"id": f"p{n}", "campaignId": OLD, "campaignName": "Old one", "createdAt": "2026-12-24T10:00:00.000Z", "status": status, "cpmTerms": {"viewsToMinimum": 3000},
            "socialMediaPost": {"authorId": "acc1", "platform": "instagram", "postUrl": f"https://www.instagram.com/reel/{n}/", "views": str(n if isinstance(n, int) else 0), "likes": 1, "postedAt": "2026-12-24T10:00:00.000Z", "durationSeconds": 21, "title": f"clip {n}"}}


def draft(i, camp, caption, status, comment=""):
    return {"accounts": [{"username": "mypage"}], "campaignId": camp, "caption": caption, "id": i, "status": status, "updatedAt": f"2026-12-2{len(FORMS)}T10:00:00.000Z", "videoUrl": {D1: "$fb", D2: "$1fb"}.get(i), "versions": [{"reviews": [{"comment": comment, "status": status}] if comment else []}]}


FIRST = "/api/submission/submissions?limit=50&creatorView=true&retainer=false&status=pending"
API = {"/api/campaign/campaigns?joined=true": [campaign(OLD, "Old one", preApproval=True), campaign(NEW, "New one", linkInBioUrl="https://x.test/bio")],
       "/api/submission/submissions/intake?campaignIds=1": [{"campaignId": OLD, "intake": "closed", "almostFull": False}, {"campaignId": NEW, "intake": "open", "almostFull": True}],
       "/api/user/social-media-accounts": {"socialMediaAccounts": [{"accountId": "acc1", "username": "mypage"}]},
       **{f"/api/submission/submissions?page={k}" if k else FIRST: [post(n) for n in range(k * 20, k * 20 + 20)] for k in range(3)}, "/api/submission/submissions?status=rejected": [post(99, "rejected")],
       "/api/campaign/campaigns/discover?limit=50": [{"id": f"o{n}", "name": f"Open {n}", "organizationName": "Brand", "budgetCents": 1000000, "metrics": {"budgetSpentCents": 200000, "approvedSubmissionCount": 40, "totalViews": 400000, "creatorCount": 9},
                                                       "payouts": [{"platform": "youtube", "payoutType": "cpm", "rateCents": 200, "minPayoutCents": 200, "maxPayoutCents": 9000}], "categories": [{"id": "podcast"}], "description": "<p>Clip  the\ntalks</p>", "referenceMaterials": [{"url": "https://drive.google.com/x"}]} for n in range(30)]}
FORMS = []
DRAFTS = [draft("d0", OLD, "First caption @brand", "rejected", "too long"), draft(D1, OLD, "First caption \U0001f680 @brand", "approved"), draft(D2, OLD, "Second caption, \"quoted\" @brand", "approved"), draft(D3, OLD, "Third caption", "changes_requested", "Add the app name")]
# as on the real page: a card further down gets the address of its video only when it comes into view
CARD = "<div class=card style='height:1500px'><div><video width=200 height=300 data-src='https://files.test%s?sig=2'></video></div><p>0/1 posted</p><button onclick=\"open_('%s')\">Submit link</button></div>"
# as on the real page: long texts stand in rows of their own (id:T<length in hex>,<text>, no line end), and a draft approved at the first try keeps the folder of its upload, not its own id
V1, V2 = f"/submission-draft/{D1}/2/v.mp4", "/submission-draft/11111111-0000-4000-8000-00000000000f/1/video"
ROWS = "".join(f"{i}:T{len(u.encode()):x},{u}" for i, u in (("1fb", f"https://files.test{V2}?sig=\u00e4b1"), ("fb", f"https://files.test{V1}?sig=1")))
TABS = "".join(f"<button role=tab onclick=\"tab('{t}')\"><span>{t}</span></button>" for t in ("Pending", "Approved", "Rejected"))
tight = lambda x: json.dumps(x, separators=(",", ":"))          # as the real page writes it
get = lambda *u: "<script>" + "".join(f"fetch({x!r});" for x in u) + "</script>"
PAGES = {"/c/campaigns": "<main>Joined</main>" + get("/api/submission/submissions/intake?campaignIds=1"),
         "/c/settings": "<main>Settings <button role=tab>Accounts</button> @mypage Instagram — Connected @otherpage YouTube 12 Sign in again</main>",
         "/c/drafts": "<main>" + TABS + "<div id=list></div></main><div role=dialog id=dlg><input placeholder='Paste a link' oninput=\"go.disabled = !value || value.includes('foreign')\"><p>@mypage can't be used here.</p><p>Not already submitted to a campaign</p><p>Posted within the last 30 minutes</p><label style='position:relative;display:block'><input type=checkbox id=box style='position:absolute;width:1px;height:1px'><span aria-hidden=true style='position:absolute;inset:0 auto auto 0;width:22px;height:22px;background:#fff'></span><span style='margin-left:30px'>I've read the requirements</span></label><button id=go disabled onclick=done_()>Submit clip</button></div>"
                      + "<script>self.__next_f = []; self.__next_f.push(@@)</script>"
                      + f"<script>const cards = {json.dumps(CARD % (V1, D1) + CARD % (V2, D2))}; let which; window.sent = []; const win = dlg; win.remove();"
                      + "function tab(t) { list.innerHTML = t == 'Approved' ? cards : ''; for (const v of list.querySelectorAll('video')) new IntersectionObserver((e, o) => e[0].isIntersecting && (v.src = v.dataset.src, o.disconnect())).observe(v) } function open_(i) { which = i; document.body.append(win) }"
                      + "function done_() { const v = win.querySelector('input').value; if (!box.checked || /late|reel.3/.test(v) || v.includes('slow') && !localStorage.slow) { if (v.includes('slow')) localStorage.slow = 1; return } sent.push([which, v]); box.checked = false; win.remove(); if (!v.includes('lost')) fetch('/api/arrive?u=' + v) }</script>" + get("/api/campaign/campaigns?joined=true"),
         "/c/submissions": "<main style='height:9000px'>" + TABS + "</main><script>let n = 1; function tab(t) { if (t == 'Rejected') fetch('/api/submission/submissions?status=rejected') }"
                           + "addEventListener('wheel', () => { if (n < 3) fetch('/api/submission/submissions?page=' + n++) })</script>" + get(FIRST, "/api/user/social-media-accounts"),
         f"/c/campaigns/{OLD}": "<main>All campaigns Old one <button onclick='menu.hidden = false'>Submit clip</button><p id=menu hidden onclick='document.body.append(tpl.content.cloneNode(true))'>A new draft</p></main><template id=tpl><div role=dialog id=form><p>Which accounts will you post on?</p>"
                                + "".join(f"<div class=row data-p={p.lower()} onclick='this.classList.toggle(\"on\")'><b>{n}</b><small>{p}</small></div>" for n, p in (("scalemindsetdaily", "Instagram"), ("scalemindsetdaily", "Youtube"), ("scale-mindset-daily", "Facebook"), ("otherpage", "Instagram")))
                                + "<input type=file onchange='ready.hidden = false'><p id=ready hidden>Ready to submit</p><textarea oninput='send.disabled = !document.querySelector(\".on\")'></textarea><button id=send disabled onclick=\"fetch('/api/draft', {method: 'POST', body: JSON.stringify([[...document.querySelectorAll('.on')].map(x => x.dataset.p + ':' + x.querySelector('b').textContent), document.querySelector('textarea').value])}).then(() => this.closest('[role=dialog]').remove())\">Submit draft for review</button></div></template>",
         f"/c/campaigns/{NEW}": "<main>All campaigns New one Joined</main>",
         "/c/discover?section=all": "<main>All campaigns " + "Open $2.00/1K " * 30 + "</main>" + get("/api/campaign/campaigns/discover?limit=50")}


def serve(route):
    path = route.request.url.removeprefix(cr.BASE)
    if path in API:
        route.fulfill(content_type="application/json", body=json.dumps({"data": API[path]}))
    elif path.startswith("/api/arrive?u="):
        API[FIRST].insert(0, post(path.rstrip("/").split("/")[-1])); route.fulfill(body="{}")
    elif path == "/api/draft":
        on, text = json.loads(route.request.post_data); FORMS.append([x.split(':')[0] for x in on])
        if "lost" not in text:
            DRAFTS.append({**draft(f"n{len(DRAFTS)}", OLD, text, "pending"), "accounts": [{"username": x.split(":")[1], "platform": x.split(":")[0], "status": "pending"} for x in on]})
        route.fulfill(body="{}")
    elif path in PAGES:
        route.fulfill(content_type="text/html", body="<!doctype html><meta charset=utf-8>" + PAGES[path].replace("@@", tight([1, ROWS + 'a:{"drafts":' + tight(DRAFTS) + "}\n"])))
    else:
        route.abort()


def main():
    T = Path(tempfile.mkdtemp())
    for d in ("state/campaigns", "campaigns/old", "campaigns/_template", "pipeline"):
        (T / d).mkdir(parents=True)
    rule = lambda i, first: yaml.safe_dump({"campaign": {"name": "x", "url": f"https://contentrewards.com/c/campaigns/{i}"}, "workflow": {"drafts_need_preapproval": first}})
    (T / "campaigns/old/rules.yaml").write_text(rule(OLD, False)); (T / "campaigns/_template/posted.csv").write_text("platform\n")
    ago = lambda **k: (dt.datetime.now(dt.timezone.utc) - dt.timedelta(**k)).strftime("%Y-%m-%dT%H:%MZ")
    reel = lambda n: f"https://www.instagram.com/reel/{n}/"
    links = "checked_at,campaign,clip_id,platform,url,hours_since_post\n" + "".join(f"{ago(days=0 if 'new' in n else 2)},old,{n},instagram,{reel(n)},0.1\n" for n in ("5", "lost", "new", "given-up", "by-hand", "new-by-hand"))
    (T / "campaigns/old/posted.csv").write_text(links); (T / "state/metrics.csv").write_text(links)
    (T / "state/submit_queue.json").write_text(json.dumps([{"id": n, "campaign": "old", "links": {"instagram": reel(n)}, "submitted": {"instagram": "ok"}, "status": s} for n, s in (("lost", "done"), ("new", "done"), ("given-up", "expired"))]))
    pages, asked = [], []

    def browser(p, headless=False):
        ctx = p.chromium.launch(headless=True).new_context(); ctx.route("**/*", serve); pg = ctx.new_page(); wait = pg.wait_for_timeout
        see = pg.wait_for_function; pg.wait_for_function = lambda js, timeout=0: see(js, timeout=1500)
        pg.wait_for_timeout = lambda ms: wait(min(ms, 300)); pages.append(pg); return ctx           # the made-up site answers at once
    cr.ROOT, cr.STATE, cr.POSTS, cr.SUBMIT_Q, cr.DEBUG = T, T / "state", T / "data" / "cr_posts.json", T / "state/submit_queue.json", T / "debug"
    cr.browser, cr.newpage, cr.logged_in, cr.human_pause = browser, lambda ctx: pages[-1], lambda page: True, lambda *_: None
    ran = []; cr.subprocess = types.SimpleNamespace(run=lambda a, **k: ran.append(a[2]) or types.SimpleNamespace(returncode=0))
    read = lambda f: json.loads((T / f).read_text())

    # 1. the daily look, then the open list
    assert cr.cmd_discover(True) == 0 and ran == ["parse", "score"]
    j, p, o = read("state/campaigns/joined.json")["campaigns"], read("data/cr_posts.json")["posts"], read("state/campaigns/open.json")["campaigns"]
    assert len(j) == 2 and j[OLD]["open"] is False and j[NEW]["open"] is True and j[NEW]["almost_full"] and j[OLD]["pay"]["youtube"] == [1.5, 4.5, 250.0] and j[OLD]["spent"] == 1234.56 and j[OLD]["name"] == "Old one", j
    assert len(p) == 61 and {x["page"] for x in p} == {"mypage"} and sorted(x["views"] for x in p)[-1] == 99 and [x["status"] for x in p].count("rejected") == 1, len(p)
    assert len(o) == 30 and o["o1"]["pay"] == {"youtube": [2.0, 2.0, 90.0]} and o["o1"]["rules"] == "Clip the talks" and "drive.google" not in json.dumps(o)
    assert yaml.safe_load((T / "campaigns/old/rules.yaml").read_text())["workflow"]["drafts_need_preapproval"] is True      # the site is right, the file was wrong
    assert not any("instagram.com/reel" in f.read_text() or "mypage" in f.read_text() for f in (*(T / "state/campaigns").glob("*.json"), T / "state/submitted.json"))
    import audit_submissions
    audit_submissions.ROOT = T; lost = audit_submissions.audit()
    assert [(x["clip"], x["why"]) for x in lost] == [("lost", "the site does not have it"), ("by-hand", "never queued for submit")] and all(x["posted"] for x in lost) and "5" in read("state/submitted.json")["links"], lost       # believed done, but it never arrived. "new" was posted after the last look
    good = (T / "work/discover.txt").read_text(); PAGES["/c/discover?section=all"] = "<main>All campaigns " + "Open $2.00/1K " * 11 + "</main>"
    assert cr.cmd_discover(True) == 3 and (T / "work/discover.txt").read_text() == good
    print("ok  joined, open and posted read exactly; posts stay private; a short page never replaces a good list")

    # 2. what the brand said about our drafts
    q = [{"id": n, "campaign": "old", "caption": c, "hook": "", "status": "draft_pending"} for n, c in (("one", "first caption @brand"), ("three", "Third caption"), ("other", "never sent"))]
    (T / "state/draft_queue.json").write_text(json.dumps(q)); cr.cmd_drafts(True)
    s = {x["id"]: (x["status"], x.get("feedback")) for x in read("state/draft_queue.json")}
    assert s == {"one": ("moved", None), "three": ("changes_requested", "Add the app name"), "other": ("draft_pending", None)} and [x["id"] for x in read("state/post_queue.json")] == ["one"], s
    print("ok  approved, sent back and still waiting are told apart by caption")

    # the same words were sent for two pages: each draft belongs to its page, and the brand's yes covers that page only. Then the owner is asked, unless they said yes before the draft was sent
    (T / "config").mkdir(); (T / "config/channels.yaml").write_text(yaml.safe_dump({"youtube": {"tube": {"handle": "tube-x1", "campaigns": ["old"]}, "same-page": {"handle": "tube-x1", "campaigns": ["another brand"]}, "other": {"campaigns": ["old"]}}, "instagram": {"other": {"campaigns": ["old"]}}})); (T / "clip.mp4").write_bytes(b"video"); (T / "state/post_queue.json").write_text("[]")
    DRAFTS.extend({**draft(i, OLD, "Twin caption", yes), "accounts": [{"username": who, "platform": "youtube", "status": yes}]} for i, who, yes in (("t1", "tube-x1", "approved"), ("t2", "other", "pending"), ("t3", "tube-x1", "approved")))
    q = [{"id": n, "campaign": "old", "caption": "Twin caption", "hook": "", "file": "clip.mp4", "status": "draft_pending", "pages": [p], **more} for n, p, more in (("first", "tube-x1", {}), ("second", "other", {}), ("never", "nobody", {}), ("mine", "tube-x1", {"owner_yes": True, "draft": "t3"}), ("no record left", "tube-x1", {}), ("newer", "tube-x1", {"created": "2099-01-01T00:00+00:00"}))]
    DRAFTS[-3]["createdAt"] = "2026-12-29T10:00:00.000Z"
    (T / "state/draft_queue.json").write_text(json.dumps(q)); ran.clear(); cr.owner_yes.asks_first = lambda: True; cr.cmd_drafts(True)
    assert {x["id"]: x["status"] for x in read("state/draft_queue.json")} == {"first": "moved", "second": "draft_pending", "never": "draft_pending", "mine": "moved", "no record left": "draft_pending", "newer": "draft_pending"}, read("state/draft_queue.json")
    a, b = read("state/post_queue.json"); assert ran == ["upload"] * 2, ran                 # the film goes where the owner can watch it
    assert (a["id"], a["status"], a["channels"], a.get("youtube")) == ("first", "asked", ["tube"], None) and a["draft"] == "t1" and a["cleared"] == {"youtube": ["tube"], "instagram": []} and (b["status"], b["youtube"], b.get("instagram")) == ("approved", "ready", None), (a, b)
    (T / "state/draft_queue.json").write_text(json.dumps(q[:1])); (T / "state/post_queue.json").write_text("[]"); cr.owner_yes.asks_first = lambda: False; cr.cmd_drafts(True)
    assert [(x["id"], x["status"], x.get("youtube"), x["channels"]) for x in read("state/post_queue.json")] == [("first", "approved", "ready", ["tube"])], "the owner does not want to be asked: the brand's yes is enough"
    print("ok  twins are told apart by their page, and a brand's yes counts for that page only")

    # drafts of the loop: the server leaves them alone; each goes out once, for all pages of ours on the form; one the site does not have is tried again
    (T / "state/post_queue.json").write_text("[]")
    q = [{"id": n, "campaign": "old", "caption": c, "hook": "", "file": "clip.mp4", "status": s} for n, c, s in (("new", "Fourth caption @brand", "mac_ready"), ("lost", "This one gets lost", "mac_ready"), ("yes", "Second caption, quoted @brand", "mac_pending"), ("again", "Third caption", "mac_ready"))]
    (T / "state/draft_queue.json").write_text(json.dumps(q)); cr.os.environ["CR_STATE"] = "the server"
    assert cr.cmd_drafts(True) == 0 and read("state/draft_queue.json") == q and not FORMS
    del cr.os.environ["CR_STATE"]; cr.cmd_drafts(True)
    s = {x["id"]: (x["status"], x.get("accounts"), x.get("error", "")[:60]) for x in read("state/draft_queue.json")}
    every = ["instagram", "youtube", "facebook"]
    assert FORMS == [every] * 3 and s["new"] == s["again"] == ("mac_pending", every, "") and s["lost"][0] == "mac_ready" and "does not have it" in s["lost"][2] and s["yes"][0] == "moved", (FORMS, s)       # "again" was sent back before: a new version may go
    assert [(x["id"], x["status"]) for x in read("state/post_queue.json")] == [("yes", "mac_approved")]
    DRAFTS.append({**draft("late", OLD, "This one gets lost", "pending"), "accounts": [{"platform": "instagram"}]}); cr.cmd_drafts(True)       # it was only slow to show: not sent twice
    assert len(FORMS) == 3 and {x["id"]: x["status"] for x in read("state/draft_queue.json")}["lost"] == "mac_pending"
    (T / "state/draft_queue.json").write_text(json.dumps([{"id": "elsewhere", "campaign": "old", "caption": "Fifth caption", "hook": "", "file": "clip.mp4", "status": "mac_ready", "pages": ["otherpage", "not-connected"]}])); cr.cmd_drafts(True)
    assert FORMS[-1] == ["instagram"] and read("state/draft_queue.json")[0]["accounts"] == ["instagram"], FORMS                  # a campaign with its own page: that page, no other
    (T / "state/draft_queue.json").write_text(json.dumps([{"id": f"many{i}", "campaign": "old", "caption": f"Caption number {i}", "hook": "", "file": "clip.mp4", "status": "ready"} for i in range(2)])); n_, cr.PER_ROUND = len(FORMS), 1
    was = [cr.cmd_drafts(True) or [x["status"] for x in read("state/draft_queue.json")] for _ in range(2)]; cr.PER_ROUND = 12
    assert was == [["draft_pending", "ready"], ["draft_pending", "draft_pending"]] and len(FORMS) == n_ + 2, was                 # many drafts at once: a part every round, because the posts wait behind them
    print("ok  a draft goes out once, for Instagram, YouTube and Facebook, and counts when the site has it")

    # 3. the link of an approved clip goes to its own draft, a clip without a draft goes nowhere
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser(pw); page = pages[-1]
        r = cr.submit_one(page, {"id": "two", "campaign": "old", "caption": "Second caption \u201cquoted\u201d @brand", "links": {"instagram": "https://www.instagram.com/reel/two/"}})
        assert r == {"instagram": "ok"} and page.evaluate("sent") == [[D2, "https://www.instagram.com/reel/two/"]], (r, page.evaluate("sent"))
        r = cr.submit_one(page, {"id": "zero", "campaign": "old", "caption": "never sent", "links": {"instagram": "https://www.instagram.com/reel/zero/"}})
        assert r["instagram"].startswith("error: no submit button") and page.evaluate("sent") == [], r
        DRAFTS[2]["accounts"] = [{"username": "mypage", "platform": "instagram", "status": "approved"}]                      # approved for Instagram only: the site refuses a YouTube link there (23 Parrot Shorts, December)
        r = cr.submit_one(page, {"id": "two", "campaign": "old", "caption": "Second caption \u201cquoted\u201d @brand", "links": {"youtube": "https://www.youtube.com/shorts/two"}})
        assert r["youtube"].startswith("error: no submit button") and page.evaluate("sent") == [], r
        # a brand's notice in front of the link form (Harley Cameron, 1 Jan 2027: two posts earned nothing because of it)
        note = lambda words: "<div role=dialog><p>Before you submit Updated 3d ago " + words + "</p><button onmousedown='t=Date.now()' onmouseup=\"if (Date.now() - t >= 250) this.parentNode.innerHTML = '<input placeholder=&quot;Paste a link&quot;>'\">Hold to confirm</button></div>"
        page.set_content(note("you confirm that you have read and followed all campaign requirements.")); cr.confirm_notice(page, page.get_by_role("dialog").last, "old")
        assert page.get_by_placeholder("Paste a link").count() == 1 and read("state/notices.json")["old"]["text"] == "Before you submit you confirm that you have read and followed all campaign requirements.", read("state/notices.json")
        cr.confirm_notice(page, page.get_by_role("dialog").last, "old")                                                     # no notice: nothing happens
        page.set_content(note("you have read the campaign requirements and agree to the new Terms of Service."))
        try:
            cr.confirm_notice(page, page.get_by_role("dialog").last, "old"); raise SystemExit("agreed to something that is the owner's to decide")
        except RuntimeError as e:
            assert "Terms of Service" in str(e) and page.get_by_placeholder("Paste a link").count() == 0
    print("ok  the link lands on its own draft and on no other")

    # the window names its rules on every visit ("Not already submitted to a campaign"), so its words prove nothing. Only the site's own list does
    item = lambda n, minutes=5, status="pending": {"id": str(n), "campaign": "old", "caption": "Second caption \u201cquoted\u201d @brand", "links": {"instagram": reel(n)}, "posted_at": ago(minutes=minutes), "status": status}
    (T / "state/submit_queue.json").write_text(json.dumps([*map(item, ("good", "slow", "late", "lost", "foreign", 3)), item("asleep", 90), item(7, 90, "urgent")]))
    assert cr.cmd_submit(True) == 0
    s = {x["id"]: (x["status"], x["submitted"].get("instagram")) for x in read("state/submit_queue.json")}
    assert s["good"] == s["slow"] == s["3"] == s["7"] == ("done", "ok") and s["asleep"] == ("expired", None), s         # 7 was sent by the owner, after our mail
    assert s["late"][0] == s["lost"][0] == s["foreign"][0] == "urgent" and "can't be used here" in s["late"][1] and "can't be used here" in s["foreign"][1] and "does not have" in s["lost"][1], s
    q = read("state/submit_queue.json"); [x.update(posted_at=ago(minutes=40)) for x in q]; (T / "state/submit_queue.json").write_text(json.dumps(q)); cr.cmd_submit(True)
    assert {x["id"]: x["status"] for x in read("state/submit_queue.json")} == {"good": "done", "slow": "done", "3": "done", "7": "done", "asleep": "expired", "late": "expired", "lost": "expired", "foreign": "expired"}
    print("ok  a refused or lost link is never booked as done")

    # 4. a newly joined campaign
    genai = types.ModuleType("google.genai"); genai.Client = lambda api_key: None
    pick = types.ModuleType("pick_moments"); text = ("folder", "name", "creator_name", "creator_about", "authorising_text", "caption_rules", "style_notes")
    pick.ask = lambda client, prompt, schema: asked.append(prompt) or {**{k: [] for k in schema["properties"]}, **{k: "New One" for k in text}, "rate_per_1k_usd": 77, "min_payout_usd": 77, "budget_left_usd": 77, "min_seconds": 15, "max_seconds": 60,
                                                                        "drafts_need_preapproval": True, "face_min_share": 0.5, "video_list": ["https://www.youtube.com/watch?v=abcdefghijk"]}
    sys.modules |= {"google": types.ModuleType("google"), "google.genai": genai, "pick_moments": pick}; sys.modules["google"].genai = genai
    cr.os.environ["GEMINI_API_KEY"] = "test"
    import sources
    sources.folder = lambda u, kind="video": ["https://drive.google.com/file/d/ONE/view"] if kind == "video" else []
    key = cr.os.environ.pop("GEMINI_API_KEY"); left = T / f"state/new_campaigns/{NEW}.json"                                          # the server has no key: it leaves the brand's facts for GitHub, and nothing from the owner's page
    assert cr.cmd_rules(True) == 0 and not asked and read(f"state/new_campaigns/{NEW}.json")["real"]["name"] == "New one" and "watch?v=abcdefghijk" in str(read(f"state/new_campaigns/{NEW}.json")["links"]) and not (T / "campaigns/new-one").exists()
    was = left.read_text(); left.write_text("{}"); assert cr.cmd_rules(True) == 0 and left.read_text() == "{}"; left.unlink(); cr.os.environ["GEMINI_API_KEY"] = key; assert was      # waits already: not written again
    assert cr.cmd_rules(True) == 0 and len(asked) == 1 and "40%+ T1 AUDIENCE" in asked[0] and "watch?v=abcdefghijk" in asked[0]
    n = yaml.safe_load((T / "campaigns/new-one/rules.yaml").read_text())
    assert n["campaign"]["url"].endswith(NEW) and n["campaign"]["name"] == "New one" and n["campaign"]["topics"] == ["business"] and n["payout"]["rate_per_1k_views_usd"] == 1.5 and n["payout"]["min_payout_usd"] == 4.5 and n["workflow"]["drafts_need_preapproval"] is False and n["platforms_allowed"] == ["instagram", "youtube"] and n["sources"]["provided_files"] == [FOLDER], n
    assert cr.cmd_rules(True) == 0 and len(asked) == 1                                                 # known now: not set up twice
    assert read("state/cr_sign_in.json") == {"youtube": ["otherpage"]}                                                 # looked at on the same visit, once an hour
    print("ok  a newly joined campaign is set up once, with the site's money and conditions")

    # 5. two runs at the same time (the helper and the loop share the profile): the second waits, then reads the queue
    cr.PROFILE, cr._main, order = T / "p" / "chrome-cr", lambda: order.append("ran") or 0, []
    first = cr.my_turn(); nap = cr.time.sleep; cr.time.sleep = lambda s: (order.append("waited"), first.close())
    assert cr.main() == 0 and order == ["waited", "ran"], order
    cr.time.sleep = nap
    print("ok  one run at a time")
    flat = cr.fact({"name": "Shop", "configuration": {"budget": 100000, "payoutModel": [{"amount": 1000, "platform": "youtube"}]}})                       # pays per accepted post, not per view (Superstore, 28 Dec 2026)
    assert flat["pay"] == {} and flat["flat"] == {"youtube": 10.0}
    # pages whose sign-in on Content Rewards has expired (startupstagedaily, 2 Jan 2027: the form closed as if all was well, and the site had nothing)
    row_ = lambda who, pl, st: f"<div><span>@{who}</span> <span>{pl}</span> — <button>{st}</button></div>"
    assert cr.signed_out(" ".join(x for x in ("All 43", "Account Platform Followers Status Actions @getaroomedits.hq Instagram — Connected @pitchroomdaily Instagram — Sign in again @scalemindsetdaily YouTube 1 Connected @start-x1 YouTube 12 Sign in again @last Instagram"))) == {"instagram": ["pitchroomdaily"], "youtube": ["start-x1"]}
    # the server keeps the newer login of every visit, only this site's part, readable for nobody else; a visit without a login changes nothing
    f, ctx = T / "login.json", types.SimpleNamespace(storage_state=lambda: {"cookies": got_, "origins": [{"origin": "https://contentrewards.com", "localStorage": []}, {"origin": "https://ads.example", "localStorage": []}]}); f.write_text("old")
    got_ = [{"name": "x", "domain": ".ads.example"}]; cr.keep_login(ctx, str(f)); assert f.read_text() == "old"
    got_ = [{"name": "__Host-cr-session", "domain": "contentrewards.com"}, {"name": "x", "domain": ".ads.example"}]; cr.keep_login(ctx, str(f)); s_ = json.loads(f.read_text())
    assert [c["name"] for c in s_["cookies"]] == ["__Host-cr-session"] and len(s_["origins"]) == 1 and oct(f.stat().st_mode)[-3:] == "600", s_
    print("ok  the server's login renews itself")
    print("PROVEN")


main()
