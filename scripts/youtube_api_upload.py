"""Official YouTube Data API v3 upload (videos.insert, resumable) to the owner's own channel.
  python scripts/youtube_api_upload.py --login                 owner, once: opens the Google consent page in the browser
  python scripts/youtube_api_upload.py FILE TITLE DESCRIPTION  prints https://www.youtube.com/shorts/<id>
Needs secrets/youtube_client.json (OAuth client the owner downloads from Google Cloud) and makes secrets/youtube_token.json
(both gitignored). Until Google approves the API audit, uploads are forced PRIVATE: that is why post_next only uses this
when config/autopilot.yaml has youtube_api_upload: true (owner flips it after approval).
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIENT, TOKEN = ROOT / "secrets" / "youtube_client.json", ROOT / "secrets" / "youtube_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def creds(login: bool, token_path: str | Path | None = None):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    tok = Path(token_path) if token_path else TOKEN
    if not token_path and os.environ.get("YT_REFRESH_TOKEN"):          # ARM / GitHub: owner pasted YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN (never committed)
        c = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"], scopes=SCOPES)
        c.refresh(Request())
        return c
    c = Credentials.from_authorized_user_file(str(tok), SCOPES) if tok.exists() else None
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


def upload(file: str, title: str, desc: str, privacy: str = "public", token_path: str | Path | None = None) -> str:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=creds(False, token_path=token_path))
    body = {"snippet": {"title": title[:95], "description": desc[:4900], "categoryId": "22"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}
    req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(file, chunksize=-1, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return f"https://www.youtube.com/shorts/{resp['id']}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--login", action="store_true")
    ap.add_argument("--token", help="path to channel OAuth token JSON (e.g. secrets/yt_tokens/9331_boardroom.json)")
    ap.add_argument("file", nargs="?"); ap.add_argument("title", nargs="?"); ap.add_argument("description", nargs="?")
    a = ap.parse_args()
    if a.login:
        creds(True, token_path=a.token)
        print("logged in. Put these 3 values in GitHub Secrets / ARM ~/yt_api.env (values are in secrets/youtube_token.json + youtube_client.json, never print them):\nYT_CLIENT_ID  YT_CLIENT_SECRET  YT_REFRESH_TOKEN")
        return 0
    if not (a.file and a.title):
        ap.error("FILE and TITLE needed")
    print(upload(a.file, a.title, a.description or "", token_path=a.token))
    return 0


if __name__ == "__main__":
    sys.exit(main())
