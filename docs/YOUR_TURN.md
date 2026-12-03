# YOUR TURN: accounts and keys

Never paste a key or password into chat. Keys go into `clipping-autopilot/.env` with `zsh scripts/set_key.sh NAME`.

## Done
- Gemini API key: in `.env` (tested OK) and in GitHub Secrets for this repo and the Pinterest repo (2026-11-27).
- Content Rewards: signed in, joined Jason Wojo + BOXABL (2026-11-27).
- 3 test clips approved by you (2026-11-27).
- GitHub repo: private at https://github.com/subuwithasuu/clipping-autopilot

## Account status (2026-11-27)
- Page name: **Scale Mindset Daily**, handle `@scalemindsetdaily` (free on YouTube and Instagram).
- **YouTube: DONE.** Brand channel https://www.youtube.com/@scalemindsetdaily (channel UCPtFNvqOb65MjT-De6d18dA),
  description + link to Wojo's YouTube published. Linked to Content Rewards.
- **TikTok: not possible from India** (banned since 2020; a VPN would break our no-fake-location rule). Ask the
  Wojo campaign if YouTube + Instagram + Facebook is OK (draft message below).
- **Facebook: DONE.** New Page "Scale Mindset Daily" (Digital creator), bio + Wojo link + website set:
  https://www.facebook.com/profile.php?id=61596844117351 . Old Pages/profiles untouched.
- **Instagram: DONE.** Brand-new `@scalemindsetdaily` (bthesiblings10@gmail.com), Creator, bio set, following 0,
  connected to the Facebook Page. Old @thehandoverbook left unchanged (logged out in Chrome).
- **Content Rewards links (2026-11-27):** Instagram ✅ Connected, YouTube ✅ Connected (Scale Mindset Daily),
  Facebook ✅ Connected (@scale-mindset-daily), verified with the public welcome Reel
  https://www.facebook.com/reel/1169213479090218 (caption code CR-QOC4LM).

Draft message to Wojo's campaign (send only if you agree):
> Hi! I'm clipping for your campaign from India, where TikTok is banned. I'll post every approved clip on
> YouTube Shorts, Instagram Reels and Facebook Reels with your bio link. Is that OK without TikTok? Thanks!

## Original plan: 4 clip accounts (about 30–45 min, all free)
Content Rewards won't accept even a draft until a social account is linked. Wojo requires every clip on **all 4**.

**Pick ONE page name and use it everywhere.** It must NOT look like Wojo's own account (no "Jason Wojo Official",
no his photo as avatar). Good examples: `Agency Growth Clips`, `Scale Mindset Daily`, `Founder Clips HQ`.

**Bio for all 4** (Wojo's rule; the link is required):
> Daily business & mindset clips from Jason Wojo 👇 Full videos on YouTube
> https://www.youtube.com/@JasonWojoOfficial

| # | Platform | Steps |
|---|---|---|
| 1 | **YouTube** | youtube.com → your picture → *Create a channel* → choose **"Use a custom name"** (a separate Brand Account under your Google login). Add the bio + link in *Customize channel*. |
| 2 | **Instagram** | New account (Instagram app → *Add account*). Then *Settings → Account type → Switch to Professional → Creator*. Add bio + link. |
| 3 | **Facebook** | facebook.com → *Pages → Create new Page* with the same name (Category: "Digital creator"). Add bio + link. Then in Instagram: *Settings → Accounts Center* → connect this Page. |
| 4 | **TikTok** | New account (TikTok app → *Add account*). Add bio; the link field appears after switching to a Business account (*Settings → Account → Switch to Business*). |

Codes, CAPTCHAs, phone checks and passwords are yours. I won't touch them.

**Then link them in Content Rewards:** open the Jason Wojo campaign → *Submit clip* → *Link account* → pick each
platform → log in and click *Allow*. Tell me when all 4 are linked and I'll submit the 3 clips as drafts, after your OK.

## Audience (both campaigns want US viewers)
- Set each new account's language to English. No VPN or fake location (that can void earnings).
- I'll schedule posts for US evenings (6–10 pm ET = 4:30–8:30 am IST next day), so posting needs to be automatic.

## LATER: automatic posting (step c)
5. **Google Cloud project** (free) → enable "YouTube Data API v3" + "YouTube Analytics API" → OAuth consent screen
   (External, set to **In production**) → Credentials → OAuth client ID → *Desktop app* → download JSON →
   save as `clipping-autopilot/secrets/client_secret.json`.
   Note: API uploads stay **locked private** until Google's audit passes (free, takes weeks). Until then: I prepare and
   schedule, you bulk-upload in YouTube Studio (~10 min/week).
6. **Meta app** (Instagram + Facebook Reels): developers.facebook.com → create app (Business) → add Instagram + Facebook
   Pages products. Development mode is enough for your own accounts. App ID + secret via `scripts/set_key.sh`.
7. **TikTok app**: developers.tiktok.com → create app → Content Posting API. Posts stay private until TikTok audits the
   app; until then you post from the TikTok app.
8. **Twitch app**: only if we add a Twitch streamer campaign.

## Cloud posting: READY (2026-11-28)
- Meta app "SMD Clip Poster" is LIVE (published 2026-11-28; dev-mode posts were invisible to Content Rewards). Own Page only. Secrets META_PAGE_TOKEN / META_PAGE_ID / META_IG_USER_ID saved.
- Dry run OK; timed test: tap -> Instagram live 30 s, Facebook live 46 s, 62 s total. Test posts deleted.
- To post an APPROVED clip: GitHub app -> clipping-autopilot -> Actions -> "Post clip now" -> Run workflow ->
  clip = wojo_clip_1 / _2 / _3 -> open the run -> copy the 2 links -> Content Rewards Drafts -> "Submit link"
  (within 30 minutes). YouTube: upload the same file in the YouTube app/Studio and submit that link too.
- 2026-11-28: all 3 Wojo drafts APPROVED; TikTok question sent to Jason Wojo's team (waiting).

## NEXT (2026-11-28): 3 small steps so the autopilot can learn and keep itself running (about 10 min)

### 1. Let the autopilot read views (Instagram + Facebook), about 3 min
The posting token can post but can't read views yet.
1. Open https://developers.facebook.com/tools/explorer → app **SMD Clip Poster** → *User Token*.
2. Under Permissions keep the ones already ticked and **add**: `pages_read_engagement`, `read_insights`,
   `instagram_manage_insights`, `pages_show_list`. Click *Generate Access Token* → choose **Scale Mindset Daily**
   (Page + Instagram) → *Allow*.
3. In Terminal: `cd ~/pro\ edit/clipping-autopilot && .venv/bin/python scripts/set_meta_secrets.py` and paste
   when asked (hidden). Check it prints "Page token expiry: NEVER".

### 2. YouTube views key (free), about 4 min
1. https://console.cloud.google.com → pick or create a project (free, no billing) → *APIs & Services* → *Library* →
   **YouTube Data API v3** → *Enable*.
2. *Credentials* → *Create credentials* → **API key** → *Edit API key* → under *API restrictions* pick
   "YouTube Data API v3" → Save.
3. Terminal: `cd ~/pro\ edit/clipping-autopilot && gh secret set YOUTUBE_API_KEY` and paste the key (hidden).

### 3. Hourly timer (cron-job.org, same as Pinterest), about 3 min
GitHub skips scheduled runs, so the outside timer starts `tick.yml` every hour.
1. https://github.com/settings/personal-access-tokens/new → name `clip-tick` → Repository access: *Only select* →
   **clipping-autopilot** → Permissions: *Actions: Read and write* → Generate. Copy it.
2. In your cron-job.org account → *Create cronjob*: title `clip tick`, URL
   `https://api.github.com/repos/subuwithasuu/clipping-autopilot/actions/workflows/tick.yml/dispatches`,
   every hour at minute 13. *Advanced*: method **POST**, headers `Authorization: Bearer <token>`,
   `Accept: application/vnd.github+json`, body `{"ref":"main"}`. Save, then *Test run* (expect 204).

When done, just say "done" and I'll check all three.

## YouTube automatic uploads (task 02, optional, slow: Google review takes weeks)
1. console.cloud.google.com > new project "Clip Uploader" > enable "YouTube Data API v3" > OAuth consent screen (External, add yourself as test user) >
   Credentials > Create OAuth client ID > Desktop app > download JSON, save as `secrets/youtube_client.json` in the repo folder.
2. Terminal: `.venv/bin/python scripts/youtube_api_upload.py --login` (browser opens, approve with your channel account).
3. Make a GitHub Pages page with the privacy text in docs/youtube-audit-application.md, then submit the audit form with those answers.
4. When Google approves: set `youtube_api_upload: true` in config/autopilot.yaml. Until then uploads stay manual from your phone.
