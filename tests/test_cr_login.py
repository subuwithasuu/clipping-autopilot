"""The Content Rewards login. Proves: the login window notices by itself that you are in and opens Gmail once for the code; a slow page never counts
as logged in; a normal Chrome on the same profile (you, or another AI tool) does not log the helper out.
Local pages and a throw-away profile: no site, no account, no Gmail. Run: .venv/bin/python tests/test_cr_login.py"""
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
os.environ["CR_HEADLESS"] = "1"
import cr_helper as cr  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

go = "<script>setTimeout(() => location = '%s', %d)</script>"
PAGES = {"/slow/c/campaigns": go % ("/login", 8000) + "loading",             # logged out, on a slow line
         "/flow/c/campaigns": go % ("/flow/login?next=x", 200),              # the real order: campaigns, login, code, campaigns
         "/flow/login?next=x": go % ("/flow/login?code", 1500) + "Enter your email",
         "/flow/login?code": go % ("/flow/c/campaigns?in", 5000) + "Verify your email",
         "/flow/c/campaigns?in": "<b>Joined</b>"}


class Site(http.server.BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        if self.path == "/set":
            self.send_header("Set-Cookie", "demo=kept; Max-Age=2592000; Path=/")
        self.end_headers()
        self.wfile.write((PAGES.get(self.path) or f"cookie: {self.headers.get('Cookie')}").encode())


srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
threading.Thread(target=srv.serve_forever, daemon=True).start()
site = f"http://127.0.0.1:{srv.server_port}"
tmp = Path(tempfile.mkdtemp())
cr.STATE, cr.PROFILE = tmp, tmp / "profile"
state = lambda: json.loads((tmp / "cr_status.json").read_text())["logged_in"]  # noqa: E731

with sync_playwright() as p:                                                    # 1. slow page
    cr.BASE = site + "/slow"
    ctx = cr.browser(p)
    assert cr.logged_in(cr.newpage(ctx)) is False and state() is False, "a slow logged-out page counted as logged in"
    page = ctx.new_page()
    page.goto(site + "/set")                                                    # 3a. the helper is "logged in"
    ctx.close()


class Stuck:                                                                    # the site does not answer: say nothing, change nothing
    url = "/c/campaigns"
    goto = wait_for_timeout = lambda *_, **__: None
    get_by_text = lambda *_: type("None_", (), {"count": lambda _s: 0})()  # noqa: E731


cr.note_login(True)
assert cr.logged_in(Stuck()) is None and state() is True, "a page that never loads changed the login state"

seen = subprocess.run([cr.CHROME, "--headless=new", f"--user-data-dir={cr.PROFILE}", "--no-first-run", "--dump-dom", site + "/any"],
                      capture_output=True, text=True, timeout=60).stdout        # 3b. a normal Chrome opens the same profile
assert "demo=kept" in seen, "a normal Chrome cannot read the helper's login: " + seen[-80:]
with sync_playwright() as p:                                                    # 3c. and the helper is still logged in
    ctx = cr.browser(p)
    page = cr.newpage(ctx)
    page.goto(site + "/any")
    assert "demo=kept" in page.content(), "a normal Chrome logged the helper out"
    ctx.close()

opened = []                                                                     # 2. the login window
cr.show_code_mail = lambda: opened.append(1)
cr.BASE, t = site + "/flow", time.time()
cr.note_login(False)
assert cr.login() == 0 and state() is True, "the login window did not notice the login"
assert opened == [1], f"Gmail opened {len(opened)} times"
print(f"PROVEN: slow page = not logged in; dead page changes nothing; a normal Chrome keeps the login; the login window closes itself after {time.time() - t:.0f} s and opens Gmail once")
