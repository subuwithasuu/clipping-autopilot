# YouTube API Services audit + quota extension: application draft (owner submits; never submit for them)
Form: Google Cloud console > APIs & Services > YouTube Data API v3 > "Quota and Compliance" > audit form
(https://support.google.com/youtube/contact/yt_api_form). Copy the answers below, adapt names.

**Project/app name:** Scale Mindset Daily Uploader   **Channel:** @scalemindsetdaily (UCPtFNvqOb65MjT-De6d18dA), owned by the applicant.
**Contact:** the owner's email (fill in).
**What the app does:** A private, single-user tool that uploads the applicant's own short videos (YouTube Shorts, made from licensed
creator-campaign material on Content Rewards) to the applicant's own channel at a rate of 1-3 per day. No other user ever signs in.
**API methods used:** videos.insert only (scope youtube.upload). Quota: 1600 units per upload, ~5000/day needed at most.
**Data handled:** OAuth refresh token (stored locally, file mode 600, never shared); video file + title + description. No viewer data is
collected, stored or shared; no third-party data access; no ads; no scraping.
**Compliance:** uses the official API only; complies with YouTube API Services Terms and Developer Policies; content follows YouTube
policies and each campaign's rules; users (the owner only) can revoke access at myaccount.google.com/permissions.
**Screencast plan (2-3 min):** 1) show the Google Cloud project + consent screen; 2) run `python scripts/youtube_api_upload.py --login` and
approve; 3) run an upload of a sample clip; 4) show it in YouTube Studio; 5) revoke access in Google account permissions.
**Privacy policy URL:** NEEDED (a one-page policy: what is stored, no sharing, how to revoke). Host as a GitHub Pages page; text below.
**Terms URL:** NEEDED (can be the same page).

## Privacy policy text (paste into a Pages page)
"Scale Mindset Daily Uploader is a personal tool used only by its owner to upload their own videos to their own YouTube channel.
It requests the youtube.upload permission. It stores an access token on the owner's computer only. It does not collect, store, sell or
share personal data of any other person. Access can be revoked any time at https://myaccount.google.com/permissions. Contact: <owner email>."
