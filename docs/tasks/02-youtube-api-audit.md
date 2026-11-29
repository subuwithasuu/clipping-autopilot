# Task 02: make YouTube uploads automatic (prepare Google's API audit)

Today YouTube uploads are manual (Google blocks sign-in in automated Chrome; hiding automation is NOT allowed).
Official path: YouTube Data API v3 uploads from an OAuth app; unaudited apps can only upload PRIVATE videos, so we
need Google's "YouTube API Services - Audit and Quota Extension" approval.
Do:
1. Write scripts/youtube_api_upload.py (google-auth-oauthlib + googleapiclient, videos.insert, resumable,
   privacyStatus from config; token saved under secrets/ which is gitignored). Owner does the one-time OAuth consent.
2. Draft docs/youtube-audit-application.md: app purpose (uploading the owner's own clips to their own channel
   UCPtFNvqOb65MjT-De6d18dA), data use, a short screencast plan, privacy policy URL (needs a page; can be a GitHub
   Pages page in the Pinterest site), terms. The OWNER submits the form; never submit for them.
3. In post_next.py: if secrets/youtube_token.json exists and config allows public API uploads, use the API;
   else keep the "upload from phone" alert.
Owner steps go in docs/YOUR_TURN.md. Never handle passwords/keys yourself.
