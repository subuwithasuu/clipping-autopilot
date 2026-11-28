#!/usr/bin/env python3
"""One-time: turn a short Graph API Explorer token into a long-lived Page token and save GitHub Secrets.

Run:  python3 scripts/set_meta_secrets.py
You paste (hidden): App ID, App secret, and the short-lived User token from Graph API Explorer.
It saves META_PAGE_TOKEN, META_PAGE_ID, META_IG_USER_ID in GitHub Secrets of subuwithasuu/clipping-autopilot and
prints only names, IDs and the token's expiry. Nothing secret is printed or written to disk.
"""
import getpass
import json
import subprocess
import urllib.parse
import urllib.request

V = "v25.0"
G = f"https://graph.facebook.com/{V}"
REPO = "subuwithasuu/clipping-autopilot"
PAGE_ID = "61596844117351"          # Scale Mindset Daily


def get(path, **params):
    url = f"{G}/{path}?" + urllib.parse.urlencode(params)
    try:
        with urllib.request.urlopen(url, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Graph API error: {e.read().decode()[:400]}")


def secret(name, value):
    subprocess.run(["gh", "secret", "set", name, "-R", REPO], input=value.encode(), check=True)
    print(f"  saved {name}")


app_id = input("App ID [Enter = SMD Clip Poster 1453297906954184]: ").strip() or "1453297906954184"
app_secret = getpass.getpass("App secret (hidden): ").strip()
short = getpass.getpass("User token from Graph API Explorer (hidden): ").strip()

long_user = get("oauth/access_token", grant_type="fb_exchange_token", client_id=app_id,
                client_secret=app_secret, fb_exchange_token=short)["access_token"]
pages = get("me/accounts", fields="id,name,access_token,instagram_business_account", access_token=long_user)["data"]
page = next((p for p in pages if p["id"] == PAGE_ID), None) or next(
    (p for p in pages if p["name"].lower() == "scale mindset daily"), None)
if not page:
    raise SystemExit("Scale Mindset Daily not found among your Pages: " + ", ".join(p["name"] for p in pages))
ig = (page.get("instagram_business_account") or {}).get("id") or (
    get(page["id"], fields="instagram_business_account", access_token=page["access_token"]).get(
        "instagram_business_account") or {}).get("id")
if not ig:
    raise SystemExit("No Instagram account is linked to the Page yet.")
dbg = get("debug_token", input_token=page["access_token"], access_token=f"{app_id}|{app_secret}")["data"]
exp = dbg.get("expires_at")
print(f"Page: {page['name']} ({page['id']}), Instagram user id: {ig}")
print("Page token expiry:", "NEVER" if exp in (0, None) else exp, "| scopes:", ", ".join(dbg.get("scopes", [])))
secret("META_PAGE_TOKEN", page["access_token"])
secret("META_PAGE_ID", page["id"])
secret("META_IG_USER_ID", ig)
print("Done. Run the 'Post clip now' workflow with dry_run=true to test.")
