# YOUR TURN: accounts and keys (step a)

Do these in one sitting (about 60–90 min). Everything is free. Never paste a key into chat: keys go into
`clipping-autopilot/.env` on your Mac, which git ignores. To open it:

```bash
cd ~/"pro edit"/clipping-autopilot && cp -n .env.example .env && open -e .env
```

## Needed now (for step b, the 3 test clips)
1. **Gemini API key.** https://aistudio.google.com/apikey → Create API key → paste it after `GEMINI_API_KEY=` in `.env`.
   You can reuse the Pinterest project's key, but a separate key keeps the free-tier limits apart.
2. **Content Rewards account.** Sign in at contentrewards.com (Whop login). Join ONE business/podcast campaign and send me its
   name. I'll write the 1-screen summary for you to approve.
3. **One sample video** from that campaign's official files (or a video from a channel the brief names). Put it in
   `clipping-autopilot/campaigns/<name>/source/`, or tell me the link from the brief.

## Needed for uploading (step c). You can do these now or later.
4. **New YouTube channel** for business clips: youtube.com → profile → Create a channel (a Brand Account works under
   your existing Google login).
5. **Google Cloud project** (free) → enable "YouTube Data API v3" and "YouTube Analytics API" → OAuth consent screen
   (External, add yourself as a user) → Credentials → OAuth client ID → *Desktop app* → Download JSON → save it as
   `clipping-autopilot/secrets/client_secret.json`.
   - Set the consent screen to **In production** (no Google review needed for your own use). In "Testing" mode the
     login expires every 7 days and uploads stop.
   - **Important:** uploads from an API project that hasn't passed Google's audit are **locked to private**, and locked
     videos can't be made public later. Until the audit passes (free form, takes weeks, needs a privacy policy page),
     the plan is: I prepare the clips, titles and schedule, and you bulk-upload them in YouTube Studio (about 10 min/week).
6. **Instagram:** switch the account to Professional (Creator) and link it to a Facebook Page → developers.facebook.com →
   create an app (Business type) → add Instagram product. While the app is in development mode it can post to accounts
   with a role on the app, which yours does, so no App Review is needed. Put the App ID and secret in `.env`.
7. **TikTok:** developers.tiktok.com → create an app → add the "Content Posting API". Until TikTok audits the app,
   API posts can only be **private (only me)**. Same plan as YouTube: auto-upload once audited; until then I prepare the
   files and you post from the TikTok app.
8. **Twitch app** (only if a campaign is a Twitch streamer): dev.twitch.tv/console → Register application →
   Client ID and secret into `.env`. Used for the official live check, Get Clips and chat.

## Decide
- **GitHub repo:** create `clipping-autopilot` as a **private** repo under subuwithasuu? (Answer yes/no; I won't push before that.)
- **Where it runs:** downloading, live recording and rendering run on **your Mac** (it has to be on and awake during
  streams and the daily run). GitHub's free runners have no GPU, a 6-hour limit, and YouTube often blocks downloads from
  their servers, so they can't do the live part. Colab is a manual extra for heavy batches.
