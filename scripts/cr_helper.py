"""Content Rewards helper: the browser steps, done by a plain script (no Claude usage).

Runs in its OWN Chrome profile (~/Library/Application Support/ClippingAutopilot/chrome-cr). The owner logs in
once with --login; no password is stored here. Owner allowed Content Rewards browser automation on 2026-11-28:
act slowly like a person (one page at a time, pauses), never click Join, never change settings.

  python scripts/cr_helper.py --login                 login window (about 28 min). Opens your Gmail when the site asks for the code; you type the 6 digits
  python scripts/cr_helper.py submit                  submit every pending link in state/submit_queue.json
  python scripts/cr_helper.py drafts                  upload "ready" drafts + read statuses of pending ones
  python scripts/cr_helper.py discover                "look", then save the Discover "All campaigns" text -> campaign_scout
  python scripts/cr_helper.py look                    your joined campaigns -> state/campaigns/joined.json, your posts with views and verdicts -> data/cr_posts.json
  python scripts/cr_helper.py inspect URL             save page text + screenshot (for fixing selectors)

Every step finds things by visible text/role (like a person reading the page). When something isn't found, it
saves data/cr_debug/<time>_<step>.png + .txt, marks the item "needs_fix", and health.py raises an issue, so the
weekly caretaker (or the owner) can fix the selector. Submissions older than 25 min that still fail are flagged
"urgent" so the owner gets the links by GitHub issue/email in time.
"""
from __future__ import annotations

import argparse
import copy
import fcntl
import json
import os
import random
import re
import shutil
import subprocess
import sys
import time
import yaml
from datetime import datetime, timedelta, timezone
from pathlib import Path

import merge_state
import owner_yes

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state"
PER_ROUND = 12      # drafts sent in one go, about 30 s each: the server gives this step 15 minutes, and the posts wait behind it
# CR_PROFILE_DIR / CR_CHANNEL let the same helper run on a Linux server (Oracle) with its own logged-in profile; CR_CHANNEL="" = bundled Chromium
PROFILE = Path(os.environ.get("CR_PROFILE_DIR") or Path.home() / "Library" / "Application Support" / "ClippingAutopilot" / "chrome-cr")
DEBUG = ROOT / "data" / "cr_debug"            # pictures of the owner's pages: private, state/ is pushed to a public repo
SUBMIT_Q = STATE / "submit_queue.json"
POSTS = ROOT / "data" / "cr_posts.json"           # the owner's posts with views and verdicts: private
BASE = "https://contentrewards.com"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def log(m: str) -> None:
    print(f"{datetime.now():%H:%M:%S} {m}", flush=True)


def human_pause(a=1.5, b=3.5) -> None:
    time.sleep(random.uniform(a, b))


def load(p: Path, d):
    return json.loads(p.read_text()) if p.exists() else d


_CTXS: list = []


def newpage(ctx):
    """First page with short default timeouts: a missing control fails in 25 s (selector in the error) instead of hanging the Mac screen."""
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.set_default_timeout(25000); pg.set_default_navigation_timeout(45000)
    return pg


def my_turn():
    """The helper and the loop share this profile, Chrome opens a profile only once, and two runs would overwrite each other's queue: wait up to 5 minutes for the other one.
    -> the lock, free again when it is closed or the process ends."""
    PROFILE.parent.mkdir(parents=True, exist_ok=True)
    lock = open(PROFILE.parent / "chrome-cr.lock", "w")
    for n in range(60):
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); break
        except BlockingIOError:
            if not n:
                log("another run is using the browser, waiting for it")
            time.sleep(5)
    return lock


def browser(p, headless=False):
    ctx = _browser(p, headless)
    _CTXS.append(ctx)
    return ctx


def _browser(p, headless=False):
    if os.environ.get("CR_STATE"):                 # Oracle ARM server: saved login cookies (owner-approved 2026-12-05), no persistent Chrome profile
        return p.chromium.launch(headless=True).new_context(storage_state=os.environ["CR_STATE"], viewport={"width": 1400, "height": 950})
    PROFILE.mkdir(parents=True, exist_ok=True)
    ch = os.environ.get("CR_CHANNEL", "chrome")
    # The same cookie key as a normal Chrome. With Playwright's own key, a normal Chrome on this profile (you, or another AI tool) wiped the login (3 times, 2026-12-23 to 25).
    return p.chromium.launch_persistent_context(str(PROFILE), **({"channel": ch, "chromium_sandbox": True, "ignore_default_args": ["--use-mock-keychain", "--password-store=basic"]} if ch else {}), headless=headless or os.environ.get("CR_HEADLESS") == "1",
                                                viewport={"width": 1400, "height": 950})


def debug(page, step: str) -> str:
    DEBUG.mkdir(parents=True, exist_ok=True)
    stem = DEBUG / f"{datetime.now():%Y%m%d-%H%M%S}_{step}"
    try:
        page.screenshot(path=str(stem) + ".png", full_page=True)
        Path(str(stem) + ".txt").write_text(f"URL: {page.url}\n" + page.locator("body").inner_text()[:20000])
    except Exception:  # noqa: BLE001
        pass
    return str(stem)


def signed_in(page) -> bool | None:
    """True: the joined campaigns are on the page. False: the login page. None: still loading."""
    if "/login" in page.url or "sign" in page.url.lower():
        return False
    return True if page.get_by_text("Joined").count() else None


def note_login(ok: bool) -> None:
    (STATE / "cr_status.json").write_text(json.dumps({"logged_in": ok, "checked": datetime.now(timezone.utc)
                                                      .isoformat(timespec="minutes")}))


def keep_login(ctx, path: str) -> None:
    """The server's saved login, renewed by what the site gave us on this visit, so that it does not end when the Mac stays closed for weeks. Nothing of other sites is kept."""
    s = ctx.storage_state(); s = {"cookies": [c for c in s["cookies"] if "contentrewards" in c["domain"]], "origins": [o for o in s["origins"] if "contentrewards" in o["origin"]]}
    if not any("session" in c["name"] for c in s["cookies"]):
        return
    new = Path(path + ".new"); new.touch(mode=0o600); new.chmod(0o600); new.write_text(json.dumps(s)); new.replace(path)


def logged_in(page) -> bool | None:
    page.goto(f"{BASE}/c/campaigns", wait_until="domcontentloaded")    # needs login (Discover is public)
    page.wait_for_timeout(5000)
    for _ in range(40):                            # a slow page used to count as logged in, so wait for proof either way
        if (ok := signed_in(page)) is not None:
            note_login(ok)
            if ok and os.environ.get("CR_STATE"):
                keep_login(page.context, os.environ["CR_STATE"])
            return ok
        page.wait_for_timeout(1000)
    log("the campaigns page did not load: login state left as it was")
    return None


def show_code_mail() -> None:
    """The owner's own Chrome, at Gmail. The owner reads and types the code; no program may do that."""
    print("The code is in your Gmail, which opens in your normal Chrome now. Type the 6 digits into the login window.")
    if Path(CHROME).exists():                      # started this way it lands in the normal Chrome; `open -a` could pick the login window
        subprocess.Popen([CHROME, "https://mail.google.com/mail/u/0/#inbox"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def login() -> int:
    from playwright.sync_api import Error, sync_playwright
    with sync_playwright() as p:
        ctx = browser(p)
        page = newpage(ctx)
        page.goto(f"{BASE}/c/campaigns")
        print("Log in to Content Rewards in this window (same account as always). It closes by itself when you are in.")
        mail = False
        try:
            for _ in range(850):                   # about 28 min, less than the limit in main()
                if signed_in(page):
                    break
                if not mail and page.get_by_text("Verify your email").count():
                    mail = True
                    show_code_mail()
                page.wait_for_timeout(2000)        # not time.sleep: Playwright sees page changes only while it waits itself, so this window never noticed a login
            else:
                raise Error("nobody logged in within 28 minutes")
            page.wait_for_timeout(3000)            # Chrome saves the session
            ctx.close()
        except Error as e:
            print(f"Not logged in: {str(e).splitlines()[0][:90]}. Run the same command again.")
            return 1
    note_login(True)
    print("logged in")
    return 0


def flat(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def site_id(url: str) -> str:
    return (url or "").split("?")[0].rstrip("/").split("/")[-1]


def rows_of(text: str) -> dict:
    """The page's data is a list of rows: id:value up to the line's end, or id:T<length in bytes, hex>,<text> without a line end. A "$fb" elsewhere means the text of row fb."""
    raw, i, out = text.encode(), 0, {}
    while m := re.compile(rb"([0-9a-f]*):(?:T([0-9a-f]+),)?").match(raw, i):
        i = m.end() + int(m[2], 16) if m[2] else raw.find(b"\n", m.end()) + 1 or len(raw)
        out[m[1].decode()] = raw[m.end():i].decode(errors="replace")
    return out


def drafts_on(page) -> list[dict]:
    """The draft records inside the Drafts page: caption, status, the brand's comments. The cards themselves show neither hook nor caption."""
    raw = re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', page.content(), re.S)
    text, out = "".join(json.loads(f'"{x}"') for x in raw), {}
    rows = rows_of(text)
    full = lambda x: rows.get(x[1:], x) if isinstance(x, str) and x[:1] == "$" else [full(y) for y in x] if isinstance(x, list) else {k: full(v) for k, v in x.items()} if isinstance(x, dict) else x
    for m in re.finditer(r'\{"accounts":\[', text):
        try:
            d = json.JSONDecoder().raw_decode(text, m.start())[0]
        except ValueError:
            continue
        if "versions" in d:
            out[d["id"]] = full(d)
    return list(out.values())


def draft_of(seen: list[dict], item: dict, plat: str = "", taken=()) -> dict | None:
    """The site's record of one of our drafts: the one noted when it was sent (item["draft"]), else same campaign, same caption, for a page of item["pages"], not older than the item and not the record of another film (taken).
    When it was sent twice, the approved one counts, else the newest. plat: only a record that covers this platform, because a brand's yes counts for the ticked accounts only."""
    camp = site_id(yaml.safe_load((ROOT / "campaigns" / item["campaign"] / "rules.yaml").read_text())["campaign"]["url"])
    who = lambda d: {a.get("username") for a in d["accounts"] if not plat or a.get("platform", plat).lower() == plat}
    fits = lambda d: d["id"][:8] == item["draft"] if item.get("draft") else (d["campaignId"] == camp and flat(d["caption"]) == flat(item["caption"]) and d["id"][:8] not in taken
                                                                         and (not item.get("pages") or who(d) & set(item["pages"])) and d.get("createdAt", "9")[:16] >= (item.get("created") or "")[:16])
    return max((d for d in seen if who(d) and fits(d)), key=lambda d: (d["status"] == "approved", d.get("updatedAt", "")), default=None)


def cleared(d: dict, campaign: str) -> dict:
    """Our channels and pages that this draft covers and that post for the campaign (config/channels.yaml). No other may post the reel: the site refuses its link, and 23 Parrot Shorts earned nothing that way (December 2026)."""
    f = ROOT / "config" / "channels.yaml"
    book = yaml.safe_load(f.read_text()) if f.exists() else {}
    yes = {(a.get("platform", "").lower(), a.get("username")) for a in d["accounts"] if a.get("status", "approved") == "approved"}
    return {p: [n for n, c in (book.get(p) or {}).items() if (p, c.get("handle", n)) in yes and campaign in c["campaigns"] and not c.get("weak")] for p in ("youtube", "instagram")}


def film_up(x: dict) -> bool:
    """The film is in the release `clips`, where the owner watches it and the server fetches it. False = it lies on the Mac, and the Mac's next run does this."""
    f, up = ROOT / x["file"], ROOT / "work" / "release" / f"{x['id']}.mp4"
    if x.get("uploaded") or not f.exists():
        return bool(x.get("uploaded"))
    if f.name != up.name:
        up.parent.mkdir(parents=True, exist_ok=True); f = shutil.copy(f, up)
    x["uploaded"] = not subprocess.run(["gh", "release", "upload", "clips", str(f), "--clobber"], cwd=ROOT, capture_output=True).returncode
    return x["uploaded"]


def fact(c: dict, q: dict | None = None) -> dict:
    """The facts we keep of one campaign record of the site. q = its "accepting clips?" record."""
    k, m, q = c["configuration"], c.get("metrics") or {}, q or {}
    need = k.get("requirement") or {}
    return {"name": c["name"].strip(), "brand": (c.get("organization") or {}).get("name", ""), "budget": (k.get("budget") or 0) / 100, "spent": m.get("budgetSpentCents", 0) / 100,
            "open": q["intake"] == "open" if q.get("intake") else None, "almost_full": bool(q.get("almostFull")), "people": m.get("creatorCount", 0),
            "approved_clips": m.get("approvedSubmissionCount", 0), "views": m.get("totalViews", 0),
            "pay": {p["platform"]: [p["rate"] / 100, p["minPayout"] / 100, p["maxPayout"] / 100] for p in k.get("payoutModel") or [] if p.get("rate")},      # per 1K views, least, most
            "flat": {p["platform"]: p["amount"] / 100 for p in k.get("payoutModel") or [] if p.get("amount")},                                     # or a fixed sum per accepted post
            "draft_first": bool(need.get("preApproval")), "show_audience": bool(need.get("demographics")), "bio_link": need.get("linkInBioUrl") or "",
            "topics": [t["id"] for t in (k.get("content") or {}).get("contentCategories") or [] if isinstance(t, dict) and t.get("id")], "rules": (k.get("content") or {}).get("guidelines") or ""}


def open_fact(x: dict) -> dict:
    """The same facts from the shorter record of the Discover list."""
    m = x.get("metrics") or {}
    return {"name": x["name"].strip(), "brand": x.get("organizationName") or "", "budget": (x.get("budgetCents") or 0) / 100, "spent": (m.get("budgetSpentCents") or 0) / 100, "people": m.get("creatorCount") or 0,
            "approved_clips": m.get("approvedSubmissionCount") or 0, "views": m.get("totalViews") or 0,
            "pay": {p["platform"]: [p["rateCents"] / 100, (p.get("minPayoutCents") or 0) / 100, (p.get("maxPayoutCents") or 0) / 100] for p in x.get("payouts") or [] if p.get("payoutType") == "cpm" and p.get("rateCents")},
            "topics": [c["id"] for c in x.get("categories") or []], "apply": bool(x.get("requiresApplication")), "rules": re.sub(r"<[^>]+>|\s+", " ", x.get("description") or "").strip()[:500]}      # only what the site shows everybody. The full rules come when you have joined


def joined_now(page) -> list[dict]:
    """The owner's joined campaigns, exactly as the Drafts page loads them for itself. One page instead of a click on every card."""
    with page.expect_response(lambda r: "/campaign/campaigns?" in r.url and "joined=true" in r.url, timeout=45000) as got:
        page.goto(f"{BASE}/c/drafts", wait_until="domcontentloaded")
    return [c for c in got.value.json()["data"] if c.get("joined")]


def site_read(page) -> bool:
    """Once a day: what the site shows the owner about every joined campaign (budget, pay, open or not, rules) and every post (views, verdict).
    Opens three pages like a person and keeps the data these pages load for themselves. Campaign facts go to state/, the owner's posts to data/, which is never pushed."""
    got: dict = {"intake": {}, "campaigns": {}, "posts": {}, "accounts": {}}
    parts = {"/submission/submissions/intake": "intake", "/submission/submissions?": "posts", "/campaign/campaigns?": "campaigns", "/user/social-media-accounts": "accounts"}

    def keep(r):
        name = next((v for k, v in parts.items() if k in r.url), "")
        if not name or not r.ok:
            return
        try:
            data = r.json()["data"]
        except Exception:  # noqa: BLE001 - the page went on before the answer was complete
            return
        for x in data["socialMediaAccounts"] if name == "accounts" else data:
            got[name][x["accountId"] if name == "accounts" else x["campaignId"] if name == "intake" else x["id"]] = x

    page.on("response", keep)
    try:
        for part in ("campaigns", "drafts", "submissions"):
            page.goto(f"{BASE}/c/{part}", wait_until="domcontentloaded")
            page.wait_for_timeout(6000)              # not time.sleep: answers are only noticed while Playwright waits
        for tab in ("Pending", "Approved", "Rejected"):
            page.locator("[role=tab]:visible").filter(has_text=tab).first.click()
            page.wait_for_timeout(2500)
            page.mouse.move(700, 600)
            still = 0
            while still < 3:                         # the list grows while you scroll
                n = len(got["posts"])
                page.mouse.wheel(0, 2500)
                page.wait_for_timeout(1200)
                still = 0 if len(got["posts"]) > n else still + 1
    finally:
        page.remove_listener("response", keep)
    joined = {i: c for i, c in got["campaigns"].items() if c.get("joined")}
    if not joined:
        log("site: no campaign data came, nothing changed"); return False
    now = datetime.now(timezone.utc).isoformat(timespec="minutes")
    facts = {i: fact(c, got["intake"].get(i)) for i, c in joined.items()}
    (STATE / "campaigns" / "joined.json").write_text(json.dumps({"read": now, "campaigns": facts}, indent=1, ensure_ascii=False))
    for f in (ROOT / "campaigns").glob("*/rules.yaml"):                         # whether a brand wants to see drafts first changes over time: the site is right
        t = f.read_text()
        live = facts.get(site_id(((yaml.safe_load(t) or {}).get("campaign") or {}).get("url", "")))
        new = re.sub(r"(?m)^(\s*drafts_need_preapproval:\s*)(true|false)", lambda x: x[1] + str(live["draft_first"]).lower(), t) if live else t
        if new != t:
            f.write_text(new); log(f"{f.parent.name}: drafts first is now {live['draft_first']}")
    who = {i: a.get("username") or a.get("displayName") or "" for i, a in got["accounts"].items()}
    posts = []
    for r in got["posts"].values():
        s = r.get("socialMediaPost") or {}
        posts.append({"id": r.get("id") or "", "url": s.get("postUrl", ""), "page": who.get(s.get("authorId"), ""), "platform": s.get("platform", ""), "campaign_id": r["campaignId"], "campaign": r.get("campaignName", "").strip(),
                      "title": (s.get("title") or "")[:120], "posted_at": s.get("postedAt") or r["createdAt"], "seconds": s.get("durationSeconds") or 0, "views": int(s.get("views") or 0), "likes": int(s.get("likes") or 0),
                      "views_to_pay": int((r.get("cpmTerms") or {}).get("viewsToMinimum") or 0), "status": r["status"], "reason": r.get("rejectionNote") or r.get("rejectionReason") or "", "ref": r.get("referenceId") or ""})
    if not posts and load(POSTS, {}).get("posts"):
        log("site: your posts did not load, the last list stays"); return False
    POSTS.parent.mkdir(exist_ok=True)
    POSTS.write_text(json.dumps({"read": now, "posts": posts}, indent=1, ensure_ascii=False))
    ours = " ".join(f.read_text() for f in (ROOT / "campaigns").glob("*/posted.csv"))
    (STATE / "submitted.json").write_text(json.dumps({"read": now, "links": sorted({tail(x["url"]) for x in posts if x["url"] and tail(x["url"]) in ours})}, indent=1))      # only links that are public here anyway: audit_submissions.py knows by them what really arrived
    log(f"site: {len(facts)} joined campaigns, {sum(f['open'] is not False for f in facts.values())} open; {len(posts)} posts")
    return True


def tail(url: str) -> str:
    """The post's own id: the same clip has the address shorts/ID here and watch?v=ID on the site."""
    return re.split(r"[/=]", url.rstrip("/"))[-1]


def arrived(page) -> set[str]:
    """The newest links the site really has."""
    with page.expect_response(lambda r: "/submission/submissions?" in r.url and "status=pending" in r.url and r.ok, timeout=45000) as got:
        page.goto(f"{BASE}/c/submissions", wait_until="domcontentloaded")
    return {tail((x.get("socialMediaPost") or {}).get("postUrl") or "") for x in got.value.json()["data"]}


def card_of(page, draft: dict | None):
    """The "Submit link" button of this draft. The cards of approved drafts look alike; only the address of the video tells them apart,
    and a card further down gets it when it comes into view. Never guess: a link on the wrong draft is a refusal."""
    video = re.sub(r"^https?://[^/]+|\?.*$", "", (draft or {}).get("videoUrl") or "") or "no such draft"
    hit = page.locator(f"xpath=//video[contains(@src,'{video}')]/ancestor::*[.//button[normalize-space()='Submit link']][1]//button[normalize-space()='Submit link']")
    for v in page.locator("video").all():
        if hit.count():
            break
        v.scroll_into_view_if_needed(timeout=5000)
        page.wait_for_timeout(800)
    return hit


def tick(dlg) -> None:
    """Without this tick the site ignores the button. The real box lies hidden under a drawn one, so .check() never reaches it: click its label."""
    box = dlg.get_by_role("checkbox").first
    if not box.is_checked():
        box.locator("xpath=ancestor::label[1]").click(timeout=8000)
    if not box.is_checked():
        raise RuntimeError("the requirements box could not be ticked")


def confirm_notice(page, dlg, campaign: str) -> None:
    """Some brands put a notice before the link form: "Before you submit ... Hold to confirm you've read this". It is the same promise as the box in the form: we know the campaign's rules and keep to them.
    Its words go to state/notices.json and from there into the owner's daily report, because they can hold a new rule. A notice about anything else (terms, money) is not agreed to here."""
    b = dlg.get_by_role("button", name=re.compile(r"hold to confirm", re.I))
    if not b.count():
        return
    text = re.sub(r"Updated \S+ ago ", "", " ".join(dlg.inner_text().split(b.first.inner_text())[0].split()))
    if "campaign requirements" not in text.lower() or re.search(r"terms of|privacy|subscri|purchase|\bfees?\b", text, re.I):
        raise RuntimeError("a notice that is not about the campaign's rules, the owner decides: " + text[:200])
    f = STATE / "notices.json"; known = load(f, {})
    if (known.get(campaign) or {}).get("text") != text:
        f.write_text(json.dumps(known | {campaign: {"text": text, "first": datetime.now(timezone.utc).isoformat(timespec="minutes")}}, indent=1, ensure_ascii=False))
    b.first.hover(); page.mouse.down(); page.wait_for_timeout(1500); page.mouse.up()
    human_pause(1, 2)


def signed_out(text: str) -> dict[str, list[str]]:
    """Our pages that the site's settings mark with "Sign in again". It takes no link of them, so posts there earn nothing."""
    out: dict[str, list[str]] = {}
    for who, platform, rest in re.findall(r"@([\w.\-]+) (Instagram|YouTube|Facebook|TikTok)((?: (?!@)\S+)*)", text):
        if "Sign in again" in rest:
            out.setdefault(platform.lower(), []).append(who.lower())
    return out


def look_sign_ins(page) -> None:
    """Keeps that list in state/cr_sign_in.json: nothing is posted on these pages (scripts/channels.py) until the owner has signed in again (scripts/cr_sign_in_again.py)."""
    page.goto(f"{BASE}/c/settings", wait_until="domcontentloaded"); human_pause(4, 6)
    tab = page.get_by_role("tab", name="Accounts"); (tab if tab.count() else page.get_by_text("Accounts", exact=True)).first.click(timeout=9000); human_pause(3, 5)
    text = " ".join(page.locator("main").last.inner_text().split())
    if "Connected" in text:                          # the list is there
        (STATE / "cr_sign_in.json").write_text(json.dumps(signed_out(text), indent=1))


def refusals(page) -> list[str]:
    """Fills with the site's own words when it refuses a link: its form closes as if all was well."""
    out: list[str] = []

    def see(r):
        if r.request.method == "POST" and r.url.split("?")[0].endswith("/submission/submissions") and not r.ok:
            try:
                out.append(r.json()["error"]["message"])
            except Exception:  # noqa: BLE001
                out.append(f"the site answered {r.status}")
    page.on("response", see); return out


def submit_one(page, item: dict) -> dict:
    """Submit each live URL of one posted clip. Returns {platform: "ok"|"error: ..."}. "ok" only says that the window closed: cmd_submit looks whether the link arrived."""
    results, no = {}, refusals(page)
    direct = None                       # campaigns without draft pre-approval: "Submit clip" on the campaign page opens the same link dialog
    try:
        import yaml
        rf = yaml.safe_load((ROOT / "campaigns" / item["campaign"] / "rules.yaml").read_text())
        if not (rf.get("workflow") or {}).get("drafts_need_preapproval") and (rf.get("campaign") or {}).get("url"):
            direct = rf["campaign"]["url"]
    except Exception:  # noqa: BLE001
        pass
    page.goto(direct or f"{BASE}/c/drafts", wait_until="domcontentloaded")
    human_pause(6, 9) if direct else human_pause(3, 5)
    seen = [] if direct else drafts_on(page)
    if seen:
        page.locator("[role=tab]:visible").filter(has_text="Approved").first.click()
        human_pause()
    for plat, url in item["links"].items():
        if item.get("submitted", {}).get(plat) == "ok":
            results[plat] = "ok"
            continue
        try:
            cards = page.get_by_role("button", name=re.compile(r"^submit clip$", re.I)) if direct else card_of(page, draft_of(seen, item, plat))
            if not cards.count():
                results[plat] = "error: no submit button on " + (direct or "/c/drafts for this draft") + " " + debug(page, f"submit_{plat}")
                continue
            cards.first.click()
            human_pause(2, 3)
            dlg = page.get_by_role("dialog").last
            confirm_notice(page, dlg, item["campaign"])
            dlg.get_by_placeholder(re.compile(r"paste a link", re.I)).fill(url)
            human_pause(1, 2)
            tick(dlg)                                      # per-clip requirements box, part of the normal flow
            final = dlg.get_by_role("button", name=re.compile(r"^submit clip$", re.I))
            for _ in range(8):                             # grey until the site has checked the link, and for good when it refuses it
                if final.is_enabled():
                    final.click()
                    page.wait_for_timeout(5000)
                    break
                page.wait_for_timeout(1000)
            txt = dlg.inner_text().lower() if dlg.count() else ""
            if dlg.count() and final.count() and final.is_visible():       # dialog still open = refused. Its rules ("Not already submitted to a campaign") are always there: no sign of anything
                results[plat] = "error: dialog stayed open: " + " ".join(txt[-420:].split())
            elif no:
                results[plat] = f"error: {no[-1]}"
                if re.search("sign-?in", no[-1], re.I) and (who := re.search(r"@([\w.\-]+)", no[-1])):
                    f = STATE / "cr_sign_in.json"; book = load(f, {}); book[plat] = sorted({*book.get(plat, []), who[1].lower().rstrip(".")}); f.write_text(json.dumps(book, indent=1))
                no.clear()
            else:
                results[plat] = "ok"                        # dialog closed = accepted
            page.keyboard.press("Escape")
            human_pause()
        except Exception as e:  # noqa: BLE001
            results[plat] = f"error: {str(e)[:120]} {debug(page, f'submit_{plat}')}"
    return results


def cmd_submit(headless: bool) -> int:
    """pending -> done (the site has every link), urgent (mail to the owner while there is still time) or expired (the site takes a link for 30 minutes only)."""
    q = load(SUBMIT_Q, []); was = copy.deepcopy(q)
    todo = [x for x in q if x.get("status") in ("pending", "retry", "urgent")]
    if not todo:
        log("nothing to submit"); return 0
    from playwright.sync_api import sync_playwright
    age = lambda x: (datetime.now(timezone.utc) - datetime.fromisoformat(x["posted_at"].replace("Z", "+00:00"))).total_seconds() / 60
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close()
            for x in todo:
                x["status"], x["error"] = "urgent" if age(x) <= 28 else "retry", "LOGIN"
            merge_state.keep(SUBMIT_Q, was, q)
            log("LOGIN needed (run --login)"); return 2
        for _ in range(2):                                # twice at once: the next run comes too late
            for x in todo:
                x.setdefault("submitted", {})
                if age(x) <= 28:
                    x["submitted"].update(submit_one(page, x))
            try:
                there = arrived(page)
            except Exception as e:  # noqa: BLE001 - nothing is proven then, the next run looks again
                there = None
                log(f"could not read which links arrived: {type(e).__name__}")
            for x in todo:
                for plat, url in x["links"].items() if there is not None else ():
                    if tail(url) in there:
                        x["submitted"][plat] = "ok"
                    elif x["submitted"].get(plat) == "ok":
                        x["submitted"][plat] = "error: the window closed, but the site does not have the link"
                x["status"] = "retry" if there is None else "done" if all(x["submitted"].get(k) == "ok" for k in x["links"]) else "urgent" if age(x) <= 28 else "expired"
                if x["status"] == "done":
                    x.setdefault("handed_in_at", datetime.now(timezone.utc).isoformat(timespec="seconds"))
                log(f"{x['id']}: {x['status']} {x['submitted']}")
            todo = [x for x in todo if x["status"] == "urgent"]
            if not todo:
                break
        ctx.close()
    merge_state.keep(SUBMIT_Q, was, q)
    return 0


def cmd_discover(headless: bool) -> int:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        try:
            if not POSTS.exists() or time.time() - POSTS.stat().st_mtime > 12 * 3600:
                site_read(page)
        except Exception as e:  # noqa: BLE001 - the list below is worth having without it
            log(f"site: {type(e).__name__}: {str(e)[:200]}")
        seen: dict = {}

        def keep(r):
            if "/campaigns/discover?" in r.url and r.ok:
                try:
                    seen.update({x["id"]: open_fact(x) for x in r.json()["data"]})
                except Exception:  # noqa: BLE001 - one part of the list less
                    pass

        page.on("response", keep)
        page.goto(f"{BASE}/c/discover?section=all", wait_until="domcontentloaded")
        try:        # cards load slowly (skeletons first); wait for real cards, not a fixed pause or a length: headings alone passed that test
            page.wait_for_function("[...document.querySelectorAll('main')].some(m => m.innerText.split('/1K').length > 20)", timeout=45000)
        except Exception:  # noqa: BLE001
            pass
        for _ in range(2):
            more = page.get_by_role("button", name=re.compile("load more", re.I))
            if not more.count():
                break
            more.first.click()
            human_pause(4, 7)
        page.wait_for_timeout(1500)      # the last answers are only taken in while Playwright waits
        text = page.locator("main", has_text="All campaigns").last.inner_text()   # the page now has 2 <main>
        ctx.close()
    if text.count("/1K") < 20:       # skeleton, or the short page for visitors: never overwrite a good list, fail loudly (it was silent for a week, twice)
        log(f"discover: only {text.count('/1K')} campaigns on the page, the list did not load"); return 3
    f = ROOT / "work" / "discover.txt"
    f.parent.mkdir(exist_ok=True)
    f.write_text(text)
    if len(seen) >= 20:
        (STATE / "campaigns" / "open.json").write_text(json.dumps({"read": datetime.now(timezone.utc).isoformat(timespec="minutes"), "campaigns": seen}, indent=1, ensure_ascii=False))
    py = str(ROOT / ".venv" / "bin" / "python")
    subprocess.run([py, "scripts/campaign_rank.py", "parse", str(f)], cwd=ROOT)
    subprocess.run([py, "scripts/campaign_rank.py", "score"], cwd=ROOT)
    return 0


CREATE_RE = re.compile(r"(new|create|add|submit|upload|start)\W+(a\W+)?(new\W+)?(draft|clip|video|post)|^(\+|upload|create draft|new draft)", re.I)


def open_draft_form(page, campaign: str) -> None:
    """Find the control that opens the draft upload form: Drafts page first, then the campaign page; text/aria/role fallbacks, one retry.
    On failure the error lists every button/link text seen, so the next fix needs no guessing (the 2026-12-05 selector was never verified live)."""
    rules = yaml.safe_load((ROOT / "campaigns" / campaign / "rules.yaml").read_text())
    seen: list[str] = []
    for attempt in range(2):
        for url in (f"{BASE}/c/drafts", rules["campaign"]["url"]):
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_load_state("networkidle", timeout=15000) if attempt else None
            page.wait_for_timeout(4000)
            for loc in (page.get_by_role("button", name=CREATE_RE), page.get_by_role("link", name=CREATE_RE),
                        page.get_by_text(CREATE_RE), page.locator("[aria-label*=raft i], [aria-label*=pload i]")):
                if loc.count():
                    try:                                  # a hidden/unclickable match must not stop the other pages/controls from being tried
                        loc.first.click(timeout=8000)
                        human_pause()
                        nd = page.get_by_text(re.compile(r"^a new draft", re.I))      # campaign page: "Submit clip" opens a menu (new draft / approved drafts)
                        if not page.locator("input[type=file]").count() and nd.count():
                            nd.first.click(timeout=8000); human_pause(2, 3)
                        if page.locator("input[type=file]").count():
                            return
                    except Exception:  # noqa: BLE001
                        continue
            seen += [t.strip()[:30] for t in page.locator("button, a[href]").all_inner_texts() if t.strip()]
    raise RuntimeError("no draft-upload control found; controls seen: " + " | ".join(dict.fromkeys(seen))[:600])


def cmd_drafts(headless: bool) -> int:
    """Read draft statuses on the Drafts page; approved drafts move to the post queue. New drafts are uploaded, and count as sent only when the site has them.
    An approved reel for our own channels goes out by itself; it waits for the owner's yes ("asked", scripts/owner_yes.py) only when the owner wants to be asked (ask_owner) and has not said yes before it was sent ("owner_yes").
    "mac_..." = made by the loop on the Mac, where the video is: only the Mac handles those, and a failed upload is tried again (core/publisher.py reports it).
    On the server a failed upload is flagged needs_fix with a debug snapshot, and health.py reports it."""
    dq = load(STATE / "draft_queue.json", []); was_dq = copy.deepcopy(dq)
    server = bool(os.environ.get("CR_STATE"))
    pending = [x for x in dq if x["status"] in ("ready", "draft_pending") or x["status"] in ("mac_ready", "mac_pending") and not server]
    if not pending:
        log("no drafts to handle"); return 0
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        page.goto(f"{BASE}/c/drafts", wait_until="domcontentloaded")
        human_pause(3, 5)
        seen, sent = drafts_on(page), []                                        # read first: uploading leaves this page
        taken = lambda x: {y["draft"] for y in dq if y is not x and y.get("draft")}
        pq = load(STATE / "post_queue.json", []); was_pq = copy.deepcopy(pq)
        state = lambda x, word: ("mac_" if x["status"].startswith("mac_") else {"pending": "draft_"}.get(word, "")) + word

        def there(x, d):                       # the site has this draft, for these pages
            x["status"], x["accounts"], x["draft"] = state(x, "pending"), [str(a.get("platform", "")).lower() for a in d["accounts"]], d["id"][:8]      # state/ is public: never the whole number
            x.setdefault("draft_submitted_at", datetime.now(timezone.utc).isoformat(timespec="minutes")); x.pop("error", None)
        for x in pending:
            if x["status"].endswith("ready"):
                x.pop("draft", None)           # a new version gets a record of its own
            d = draft_of(seen, x, taken=taken(x)) or {}
            if x["status"].endswith("ready") and d and not re.search("reject|change", d.get("status", "")):
                there(x, d)                    # it did arrive the last time: never send it twice
            if x["status"].endswith("pending"):
                notes = [r["comment"] for v in d.get("versions", []) for r in v.get("reviews", []) if r.get("comment")]
                if d:
                    x["draft"] = d["id"][:8]
                if d.get("status") == "approved":
                    ok = cleared(d, x["campaign"])
                    if x["status"].startswith("mac_") or not any(ok.values()):
                        pq.append({**x, "status": state(x, "approved")})
                    elif not film_up(x):
                        log(f"{x['id']}: approved, its film is still on the Mac"); continue
                    else:
                        x["owner_yes"] = x.get("owner_yes") or not owner_yes.asks_first()
                        pq.append({**x, "cleared": ok, "note": "approved by the brand", "status": "approved" if x["owner_yes"] else "asked", **({"channels": ok["youtube"]} if ok["youtube"] else {}),
                                   **({p: x.get(p) or "ready" for p in ok if ok[p]} if x.get("owner_yes") else {})})
                    x["status"] = "moved"
                elif "reject" in d.get("status", "") or "change" in d.get("status", ""):
                    x["status"], x["feedback"] = ("rejected" if "reject" in d["status"] else "changes_requested"), (notes or [""])[-1][:300]
                continue
            if len(sent) >= PER_ROUND:
                continue
            try:                                     # status "ready": upload as a new draft
                if not (ROOT / x["file"]).exists() and x.get("uploaded"):    # cloud-made clip lives in release `clips`
                    wd = ROOT / "work" / "release"; wd.mkdir(parents=True, exist_ok=True)
                    subprocess.run(["gh", "release", "download", "clips", "--pattern", f"{x['id']}.mp4", "--dir", str(wd), "--clobber"], cwd=ROOT, capture_output=True)
                    x["file"] = str(wd / f"{x['id']}.mp4")
                open_draft_form(page, x["campaign"])
                human_pause()
                page.set_input_files("input[type=file]", str(ROOT / x["file"]))
                dlg = page.locator("[role=dialog]").last
                dlg.get_by_text(re.compile(r"Ready to submit", re.I)).wait_for(timeout=60000)
                human_pause(1.0, 2.0)
                rf = yaml.safe_load((ROOT / "campaigns" / x["campaign"] / "rules.yaml").read_text()) or {}
                # The form lists every account of yours. Tick each row that has one of this campaign's names (from the loop, else rules.yaml workflow.draft_accounts); a YouTube
                # channel often has the name of the Instagram page. A page that is not ticked is not covered by the brand's yes, and the site refuses its links
                names = x.get("pages") or (rf.get("workflow") or {}).get("draft_accounts") or ["scalemindsetdaily", "scale-mindset-daily"]
                rows = [r for n in names for r in dlg.get_by_text(n, exact=True).all()]
                if not rows:
                    raise RuntimeError(f"none of {names} is on the form")
                for r in rows:
                    r.click(timeout=8000)
                    human_pause(0.8, 1.5)
                cap = dlg.get_by_placeholder(re.compile(r"caption", re.I)).first
                if not cap.count():
                    cap = dlg.locator("textarea, [role=textbox], [contenteditable=true]").last
                cap.scroll_into_view_if_needed(timeout=8000)
                cap.click(timeout=8000)
                cap.fill(x["caption"])
                human_pause(0.5, 1.0)
                btn = dlg.get_by_role("button", name=re.compile(r"submit draft|^(submit|upload|save|send)", re.I)).last
                btn.scroll_into_view_if_needed(timeout=8000)
                if btn.is_disabled():
                    raise RuntimeError("submit button is still disabled after filling caption")
                btn.click()
                btn.wait_for(state="hidden", timeout=20000)
                human_pause(2.0, 3.0)
                sent.append(x)
            except Exception as e:  # noqa: BLE001
                x["error"] = f"{str(e)[:120]} {Path(debug(page, 'draft_upload')).name}"
                x["status"] = x["status"] if x["status"].startswith("mac_") else "needs_fix"
        if sent:
            page.goto(f"{BASE}/c/drafts", wait_until="domcontentloaded")
            human_pause(3, 5)
            seen = drafts_on(page)
        for x in reversed(sent):               # the last one sent is the newest there
            d = draft_of(seen, x, taken=taken(x))
            if d and not re.search("reject|change", d.get("status", "")):
                there(x, d); log(f"{x['id']}: draft sent for {', '.join(x['accounts'])}")
            else:
                x["error"] = "the form closed, but the site does not have it"
                x["status"] = x["status"] if x["status"].startswith("mac_") else "draft_pending"
        ctx.close()
    merge_state.keep(STATE / "draft_queue.json", was_dq, dq)
    merge_state.keep(STATE / "post_queue.json", was_pq, pq)
    return 0


RULES_SCHEMA = {"type": "OBJECT", "properties": {
    "folder": {"type": "STRING"}, "name": {"type": "STRING"},
    "creator_name": {"type": "STRING"}, "creator_about": {"type": "STRING"},
    "names": {"type": "ARRAY", "items": {"type": "STRING"}},
    "rate_per_1k_usd": {"type": "NUMBER"}, "budget_total_usd": {"type": "NUMBER"}, "budget_left_usd": {"type": "NUMBER"},
    "min_payout_usd": {"type": "NUMBER"}, "max_payout_per_clip_usd": {"type": "NUMBER"},
    "platforms_allowed": {"type": "ARRAY", "items": {"type": "STRING"}},
    "pays_countries": {"type": "ARRAY", "items": {"type": "STRING"}},
    "drafts_need_preapproval": {"type": "BOOLEAN"},
    "video_list": {"type": "ARRAY", "items": {"type": "STRING"}},
    "provided_files": {"type": "ARRAY", "items": {"type": "STRING"}},
    "authorising_text": {"type": "STRING"},
    "min_seconds": {"type": "NUMBER"}, "max_seconds": {"type": "NUMBER"},
    "required_mentions": {"type": "ARRAY", "items": {"type": "STRING"}},
    "required_hashtags": {"type": "ARRAY", "items": {"type": "STRING"}},
    "caption_rules": {"type": "STRING"},
    "banned_styles": {"type": "ARRAY", "items": {"type": "STRING"}},
    "allowed_layouts": {"type": "ARRAY", "items": {"type": "STRING", "enum": [
        "speaker_full", "speaker_card", "graphic_full", "kinetic_text", "pip", "split"]}},
    "face_min_share": {"type": "NUMBER"}, "style_notes": {"type": "STRING"},
    "questions_for_owner": {"type": "ARRAY", "items": {"type": "STRING"}}},
    "required": ["folder", "name", "creator_name", "creator_about", "names", "rate_per_1k_usd", "platforms_allowed",
                 "drafts_need_preapproval", "video_list", "provided_files", "authorising_text", "min_seconds",
                 "max_seconds", "required_mentions", "required_hashtags", "caption_rules", "banned_styles",
                 "allowed_layouts", "face_min_share", "style_notes", "questions_for_owner"]}


def write_rules(client, ask, url: str, real: dict, links: list[str], text: str = "") -> str:
    """campaigns/<folder>/rules.yaml from what a brand says about its campaign. real = fact(), text = more words of its page. -> folder, "" when the model has no answer now."""
    import sources
    footage = [h for h in links if "drive.google.com/file/d/" in h or "/folders/" in h and sources.folder(h)]
    links = links + [d for h in links if "/folders/" in h for d in sources.folder(h, "doc")][:5]                    # the brief often lies in that folder
    text = f"{real['name']}\n{real['rules']}\n\n{text}"
    docs_text = ""                       # briefs in public Google Docs often hold the rules + source videos
    for h in links:
        m = re.search(r"docs\.google\.com/document/d/([\w-]+)", h)
        if m:
            try:
                import urllib.request
                with urllib.request.urlopen(f"https://docs.google.com/document/d/{m.group(1)}/export?format=txt",
                                            timeout=30) as resp:
                    docs_text += "\n--- BRIEF DOC ---\n" + resp.read().decode("utf-8", "replace")[:12000]
            except Exception as e:  # noqa: BLE001
                log(f"brief doc not readable: {e}")
    r = ask(client, f"""This is the page of a Content Rewards clipping campaign the owner just joined. Fill the
fields for our clipping pipeline (we clip their long-form videos into short vertical clips for Instagram Reels,
Facebook Reels and YouTube Shorts; TikTok is impossible for us). Use ONLY what the page says; quote the exact text
that allows clipping in authorising_text; put anything unclear in questions_for_owner. folder = short lowercase
slug (e.g. jason-wojo). allowed_layouts: drop split unless required; drop graphic_full/kinetic_text if the brief
demands the person/product on screen all the time; face_min_share 0.55 default, higher if they want the
person/product visible. video_list = source video links the page gives (only those).
Source videos are often listed in the brief doc: put every YouTube link there in video_list (not docs, not
frame.io/drive folders; list those in provided_files instead).
PAGE TEXT: {text}
LINKS ON PAGE: {links[:60]}
{docs_text}""", RULES_SCHEMA)
    if not r:
        return ""
    r |= {k: r.get(k) or [] for k, v in RULES_SCHEMA["properties"].items() if v["type"] == "ARRAY"}              # some models answer null for an empty list
    r["provided_files"] = list(dict.fromkeys([*r["provided_files"], *footage]))              # the brand's own footage never depends on what the model noticed
    if real["pay"]:                      # money and conditions come from the site, never from the model
        r |= {"name": real["name"], "platforms_allowed": list(real["pay"]), "rate_per_1k_usd": max(p[0] for p in real["pay"].values()), "min_payout_usd": min(p[1] for p in real["pay"].values()),
              "max_payout_per_clip_usd": max(p[2] for p in real["pay"].values()), "budget_total_usd": real["budget"], "budget_left_usd": round(real["budget"] - real["spent"]), "drafts_need_preapproval": real["draft_first"]}
    folder = re.sub(r"[^a-z0-9-]+", "-", r["folder"].lower()).strip("-")[:40] or "campaign"
    d = ROOT / "campaigns" / folder
    if (d / "rules.yaml").exists():
        folder += "-2"; d = ROOT / "campaigns" / folder
    d.mkdir(parents=True, exist_ok=True)
    rules = {
        "campaign": {"name": r["name"], "url": url, "joined_on": datetime.now().strftime("%Y-%m-%d"),
                     "approved_by_owner": True, "topics": real["topics"], "created_by": "cr_helper rules (Gemini) - check once"},
        "creator": {"name": r["creator_name"], "about": r["creator_about"], "names": r["names"]},
        "format": {"allowed_layouts": r["allowed_layouts"], "face_min_share": r["face_min_share"],
                   "notes": r["style_notes"]},
        "payout": {"rate_per_1k_views_usd": r["rate_per_1k_usd"], "budget_total_usd": r.get("budget_total_usd"),
                   "budget_left_usd": r.get("budget_left_usd"), "min_payout_usd": r.get("min_payout_usd"),
                   "max_payout_per_clip_usd": r.get("max_payout_per_clip_usd"),
                   "pays_countries": r.get("pays_countries", [])},
        "sources": {"video_list": r["video_list"], "provided_files": r["provided_files"],
                    "authorising_text": r["authorising_text"]},
        "platforms_allowed": r["platforms_allowed"],
        "workflow": {"drafts_need_preapproval": r["drafts_need_preapproval"], "submit_link_after_posting": True},
        "audience": {"target": "US / tier-1 viewers"},
        "clip": {"min_seconds": r["min_seconds"] or 15, "max_seconds": r["max_seconds"] or 90,
                 "required_mentions": r["required_mentions"], "required_hashtags": r["required_hashtags"],
                 "caption_style": r["caption_rules"], "banned_styles": r["banned_styles"],
                 "hook_styles_allowed": ["cold_open", "bold_line", "open_loop"]},
        "questions_for_owner": r["questions_for_owner"]}
    (d / "rules.yaml").write_text(yaml.safe_dump(rules, sort_keys=False, allow_unicode=True, width=110))
    (d / "posted.csv").write_text((ROOT / "campaigns" / "_template" / "posted.csv").read_text())
    if not r["video_list"] and not r["provided_files"]:
        rules["status"] = "paused"
        (d / "rules.yaml").write_text(yaml.safe_dump(rules, sort_keys=False, allow_unicode=True, width=110))
    return folder


def cmd_rules(headless: bool) -> int:
    """Joined campaigns without campaigns/<folder>/rules.yaml. With the model's key (the Mac): read the campaign page, Gemini writes the rules. The server has no key: it leaves the brand's own facts in
    state/new_campaigns/<id>.json, and GitHub goes on from there (scripts/new_campaign.py). Never the text of a page the owner is signed in to: the repository is public.
    The owner joining = approval (owner rule 2026-11-28), so production starts by itself."""
    import yaml
    key = os.environ.get("GEMINI_API_KEY"); wait = STATE / "new_campaigns"; known = {f.stem for f in wait.glob("*.json")}
    if key:
        sys.path.insert(0, str(ROOT / "pipeline"))
        from pick_moments import ask
        from google import genai
    for f in (ROOT / "campaigns").glob("*/rules.yaml"):
        known.add(((yaml.safe_load(f.read_text()) or {}).get("campaign") or {}).get("url", "").rstrip("/").split("/")[-1])
    from playwright.sync_api import sync_playwright
    made = 0
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        new = [c for c in joined_now(page) if c["id"] not in known]
        try:
            look_sign_ins(page)
        except Exception as e:  # noqa: BLE001 - the list stays as it was
            log(f"settings not read: {type(e).__name__}"); page.goto("about:blank")
        if not new:
            ctx.close(); log("0 new campaign(s) set up"); return 0
        client = genai.Client(api_key=key) if key else None
        found = lambda us: list(dict.fromkeys(h for h in us if re.search(r"youtu|twitch\.tv|rumble\.com|archive\.org|drive\.google|dropbox|docs\.google", h)))
        for c in new[:3]:
            url, real = f"{BASE}/c/campaigns/{c['id']}", fact(c); refs = [m.get("url") or "" for m in c["configuration"].get("referenceMaterial") or []]
            if not key:
                wait.mkdir(parents=True, exist_ok=True); (wait / f"{c['id']}.json").write_text(json.dumps({"url": url, "real": real, "links": found([*refs, *re.findall(r"https?://[^\s\"'<>)\]]+", real["rules"])])}, indent=1, ensure_ascii=False))
                log(f"new campaign: {real['name']}, GitHub goes on with it"); made += 1; continue
            page.goto(url, wait_until="domcontentloaded")
            human_pause(4, 6)
            for b in page.get_by_text(re.compile(r"^show more$", re.I)).all()[:3]:
                try:
                    b.click(); human_pause(1, 2)
                except Exception:  # noqa: BLE001
                    pass
            links = found(refs + page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)"))
            made += bool(write_rules(client, ask, url, real, links, page.locator("main").last.inner_text()[:15000]))
        ctx.close()
    log(f"{made} new campaign(s) set up")
    return 0


def main() -> int:
    import signal
    signal.signal(signal.SIGALRM, lambda *_: (_ for _ in ()).throw(TimeoutError("cr_helper hard time limit (30 min)")))
    signal.alarm(1800)                            # whatever hangs, this process ends in 30 min and the finally below closes the browser
    lock = my_turn()
    try:
        return _main()
    finally:
        for c in _CTXS:
            try:
                c.close()
            except Exception:  # noqa: BLE001
                pass
        lock.close()


def cmd_formats(headless: bool) -> int:
    """Read-only: 'Formats to follow' text of each joined campaign page -> state/format_to_follow/<slug>.md (text + counts only, no media saved). 17:00-04:00 IST only."""
    import yaml
    from playwright.sync_api import sync_playwright
    out = ROOT / "state" / "format_to_follow"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = browser(p, headless)
        page = newpage(ctx)
        if not logged_in(page):
            ctx.close(); log("LOGIN needed"); return 2
        for f in sorted((ROOT / "campaigns").glob("*/rules.yaml")):
            url = ((yaml.safe_load(f.read_text()) or {}).get("campaign") or {}).get("url", "")
            if not url:
                continue
            page.goto(url, wait_until="domcontentloaded")
            human_pause(5, 8)
            text = page.locator("main").last.inner_text()
            i = text.lower().find("formats to follow")
            block = text[i:i + 2500] if i >= 0 else "(no 'Formats to follow' section found)"
            extra = ""
            btn = page.get_by_text(re.compile(r"watch all", re.I))
            if i >= 0 and btn.count():
                try:
                    btn.first.click(); human_pause(3, 5)
                    vids = page.eval_on_selector_all("video", "els => els.map(e => [Math.round(e.duration || 0), e.videoWidth, e.videoHeight])")
                    extra = f"\n\nvideos in viewer: {len(vids)} (duration s, w, h): {vids[:12]}\nviewer text: {page.locator('body').inner_text()[:1200]}"
                except Exception as e:  # noqa: BLE001
                    extra = f"\n\nviewer not opened: {str(e)[:100]}"
            (out / f"{f.parent.name}.md").write_text(f"# Formats to follow: {f.parent.name}\n\n{block}{extra}\n")
            log(f"formats read: {f.parent.name}")
            human_pause(6, 10)
        ctx.close()
    return 0


def _main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", nargs="?", choices=["submit", "drafts", "discover", "look", "inspect", "rules", "formats"])
    ap.add_argument("url", nargs="?")
    ap.add_argument("--login", action="store_true")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args()
    if a.login:
        return login()
    if a.cmd == "submit":
        return cmd_submit(a.headless)
    if a.cmd == "drafts":
        return cmd_drafts(a.headless)
    if a.cmd == "discover":
        return cmd_discover(a.headless)
    if a.cmd == "look":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            page = newpage(browser(p, a.headless))
            if not logged_in(page):
                log("LOGIN needed (run --login)"); return 2
            return 0 if site_read(page) else 3
    if a.cmd == "formats":
        return cmd_formats(a.headless)
    if a.cmd == "rules":
        try:
            from dotenv import load_dotenv
            load_dotenv(ROOT / ".env")
        except ImportError:
            pass
        return cmd_rules(a.headless)
    if a.cmd == "inspect":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            ctx = browser(p, a.headless)
            page = newpage(ctx)
            page.goto(a.url or f"{BASE}/c/drafts", wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            print(debug(page, "inspect"))
            ctx.close()
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
