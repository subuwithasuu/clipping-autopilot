"""Official YouTube Data API v3 upload (videos.insert, resumable) to the owner's own channel.
  python scripts/youtube_api_upload.py --login                 owner, once per channel: opens the Google page in the browser; the key is saved under the name of the channel that was really chosen
  python scripts/youtube_api_upload.py FILE TITLE DESCRIPTION  prints https://www.youtube.com/shorts/<id>
Needs secrets/youtube_client.json (OAuth client the owner downloads from Google Cloud) and makes secrets/youtube_token.json
(both gitignored). Since 2 Nov 2026 API uploads are public without Google's audit (developers.google.com/youtube/v3/revision_history).
post_next only uses this when config/autopilot.yaml has youtube_api_upload: true (the owner's switch).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIENT, TOKEN = ROOT / "secrets" / "youtube_client.json", ROOT / "secrets" / "youtube_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly"]      # readonly: a new key can say whose it is. Keys made before 31 Dec 2026 can only upload


def creds(login: bool, token_path: str | Path | None = None):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    tok = Path(token_path) if token_path else TOKEN
    if not token_path and os.environ.get("YT_REFRESH_TOKEN"):          # ARM / GitHub: owner pasted YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (never committed)
        c = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"], scopes=SCOPES[:1])
        c.refresh(Request())
        return c
    c = Credentials.from_authorized_user_file(str(tok)) if tok.exists() else None      # with the rights it was made with: asking for more is refused
    if c and c.expired and c.refresh_token:
        c.refresh(Request())
    if not c or not c.valid:
        if not login:
            sys.exit("not logged in: run `python scripts/youtube_api_upload.py --login` (owner, once)")
        from google_auth_oauthlib.flow import InstalledAppFlow
        c = InstalledAppFlow.from_client_secrets_file(str(CLIENT), SCOPES).run_local_server(port=0)
    tok.parent.mkdir(exist_ok=True)
    tok.write_text(c.to_json())
    tok.chmod(0o600)
    return c


def handle_of(token: str) -> str:
    with urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", headers={"Authorization": f"Bearer {token}"}), timeout=30) as r:
        return ((json.loads(r.read()).get("items") or [{}])[0].get("snippet", {}).get("customUrl") or "").lower()


def wrong_channel(token_path, handle: str, video: str) -> str:
    """'' when the key really belongs to @handle, otherwise why nothing may go out. On 31 Dec 2026 six of seven keys stood next to the wrong channel."""
    c = creds(False, token_path=token_path)
    try:
        if any(s.endswith(("/youtube.readonly", "/youtube")) for s in c.scopes or []):
            is_ = handle_of(c.token); return "" if is_ == "@" + handle.lower() else f"the key belongs to another channel ({is_ or 'none'})"
        # An upload-only key cannot ask for its own name. A thumbnail that is no picture is always refused and changes nothing, but the reason differs for a video of our own.
        with urllib.request.urlopen(urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?uploadType=media&videoId={video}", b"abc", {"Authorization": f"Bearer {c.token}", "Content-Type": "image/jpeg"}, method="POST"), timeout=30):
            return "YouTube took a picture that is none"
    except urllib.error.HTTPError as e:
        try:
            m = json.loads(e.read())["error"]["message"]
        except (ValueError, KeyError):
            m = f"error {e.code}"
        return "" if "custom video thumbnails" in m or "image content is invalid" in m else "the key belongs to another channel" if "for the specified video" in m else f"could not check the channel: {m[:120]}"


def send(file: str, title: str, desc: str, privacy: str = "public", token_path: str | Path | None = None) -> dict:
    """Upload one video, plain web requests only (the server has no Google client library). -> YouTube's answer: id, and on which channel it is."""
    pas, size = creds(False, token_path=token_path).token, os.path.getsize(file)
    body = {"snippet": {"title": title[:95], "description": desc[:4900], "categoryId": "22"}, "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
    ask = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {pas}", "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
    with urllib.request.urlopen(ask, timeout=60) as r:
        where = r.headers["Location"]
    with open(file, "rb") as f, urllib.request.urlopen(urllib.request.Request(where, f, {"Content-Type": "video/mp4", "Content-Length": str(size)}, method="PUT"), timeout=1200) as r:
        return json.loads(r.read())


def upload(file: str, title: str, desc: str, privacy: str = "public", token_path: str | Path | None = None) -> str:
    return f"https://www.youtube.com/shorts/{send(file, title, desc, privacy, token_path)['id']}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--login", action="store_true")
    ap.add_argument("--token", help="path to channel OAuth token JSON (e.g. secrets/yt_tokens/9331_boardroom.json)")
    ap.add_argument("file", nargs="?"); ap.add_argument("title", nargs="?"); ap.add_argument("description", nargs="?")
    a = ap.parse_args()
    if a.login:
        tmp = ROOT / "secrets" / "new_key.json"; tmp.unlink(missing_ok=True); who = handle_of(creds(True, token_path=tmp).token).lstrip("@")
        if not who:
            sys.exit("This Google account has no YouTube channel. Choose the channel on the Google page and try again.")
        to = ROOT / "secrets" / "yt_tokens" / f"{who}.json"; to.parent.mkdir(exist_ok=True); tmp.replace(to); print(f"This key belongs to @{who}, saved as {to.name}")
        print("logged in. Put these 3 values in GitHub Secrets / ARM ~/yt_api.env (values are in secrets/youtube_token.json + youtube_client.json, never print them):\nYT_CLIENT_ID  YT_CLIENT_SECRET  YT_REFRESH_TOKEN")
        return 0
    if not (a.file and a.title):
        ap.error("FILE and TITLE needed")
    print(upload(a.file, a.title, a.description or "", token_path=a.token))
    return 0


if __name__ == "__main__":
    sys.exit(main())
