"""Official YouTube Data API v3 upload (videos.insert, resumable) to the owner's own channel.
  python scripts/youtube_api_upload.py --login                 owner, once: opens the Google consent page in the browser
  python scripts/youtube_api_upload.py FILE TITLE DESCRIPTION  prints https://www.youtube.com/shorts/<id>
Needs secrets/youtube_client.json (OAuth client the owner downloads from Google Cloud) and makes secrets/youtube_token.json
(both gitignored). Until Google approves the API audit, uploads are forced PRIVATE: that is why post_next only uses this
when config/autopilot.yaml has youtube_api_upload: true (owner flips it after approval).
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIENT, TOKEN = ROOT / "secrets" / "youtube_client.json", ROOT / "secrets" / "youtube_token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def creds(login: bool):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    c = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if c and c.expired and c.refresh_token:
        c.refresh(Request())
    if not c or not c.valid:
        if not login:
            sys.exit("not logged in: run `python scripts/youtube_api_upload.py --login` (owner, once)")
        from google_auth_oauthlib.flow import InstalledAppFlow
        c = InstalledAppFlow.from_client_secrets_file(str(CLIENT), SCOPES).run_local_server(port=0)
    TOKEN.parent.mkdir(exist_ok=True)
    TOKEN.write_text(c.to_json())
    TOKEN.chmod(0o600)
    return c


def upload(file: str, title: str, desc: str, privacy: str = "public") -> str:
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    yt = build("youtube", "v3", credentials=creds(False))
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
    ap.add_argument("file", nargs="?"); ap.add_argument("title", nargs="?"); ap.add_argument("description", nargs="?")
    a = ap.parse_args()
    if a.login:
        creds(True); print("logged in"); return 0
    if not (a.file and a.title):
        ap.error("FILE and TITLE needed")
    print(upload(a.file, a.title, a.description or ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
