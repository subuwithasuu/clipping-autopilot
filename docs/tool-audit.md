# Tool audit (read-only, 2026-11-26)

Both repos were cloned into a temporary folder and read. Nothing has been installed.

## PeakCut — github.com/haziqahmedqasmi/PeakCut (main tool)
- **Licence:** MIT. **Age:** first commit 2026-11-14, 66 commits, last commit 2026-11-26 (commit 604b7af). Very young, so
  expect bugs and pin this exact commit.
- **Runs on:** a local web dashboard (`python -m studio.server`, http://127.0.0.1:8765), CPU only. Speech-to-text runs
  locally (sherpa-onnx, about 480 MB model downloaded once). No NVIDIA GPU needed.
- **Keys:** one AI key (Gemini free tier works, `gemini-2.5-flash`). Optional Google OAuth client (YouTube), Instagram
  and TikTok app credentials for posting.
- **Downloads:** yt-dlp for YouTube/Twitch/Kick, the speech model from GitHub (k2-fsa), fonts bundled.
- **Network calls:** the chosen AI provider, YouTube/Google OAuth, graph.facebook.com / graph.instagram.com,
  open.tiktokapis.com (all official posting APIs). Optional Telegram/Discord webhooks for alerts.
  A GitHub update check (`studio/updates.py`); **auto-update is off by default and stays off**.
- **Breaks our rules, must stay switched off:**
  1. `studio/campaigns.py` reads Content Rewards' public discover page every 30 min (scraping). Don't use the
     Campaigns page; we block it in code before first run.
  2. `studio/profiles.py` / `discover.py` check Twitch live status through `gql.twitch.tv` (Twitch's private website API,
     using Twitch's own web Client-ID). Not official. Replace with the official Helix API (`GET /streams`).
  3. Kick channel and chat data come from `kick.com/api/v2/...` (internal endpoints). Replace with Kick's official
     developer API or skip Kick.
  - Twitch chat via `irc.chat.twitch.tv` is the official chat interface: OK.
- **Verdict:** usable once the three items above are disabled or replaced. Feature fit is good (captions, hooks,
  live rolling buffer, chat signal, posting with spacing + daily caps).

## opensource-clipping — github.com/NaufalRizqullah/opensource-clipping (2+ speaker test)
- **Licence:** MIT. Version 1.12.0, commit 1d89eb0 (2026-11-25). Large (~34k lines), mature, comments in Indonesian.
- **Keys:** Gemini key required. Optional: HF token (pyannote speaker split-screen), Pexels (B-roll, not needed),
  Meta Page token (FB Reels), YouTube OAuth.
- **Downloads:** yt-dlp, Google Drive (gdown), faster-whisper models, YOLO face model (huggingface Bingsu/adetailer),
  MediaPipe face model, fonts from jsDelivr/GitHub, edge-tts voice (optional voiceover).
- **GPU:** NVIDIA is the default, but there's a CPU path: `--whisper-device cpu`; the encoder falls back to libx264.
  Use `--whisper-model small` or `medium` on the Mac (large-v3 on CPU is very slow). Colab/Kaggle notebooks are
  included for GPU runs.
- **Local files:** `--reuse-source-video file.mp4` (it still requires a `--url` value).
- **Music:** bundled Pixabay tracks; Pixabay allows video use, but these tracks sometimes get Content ID claims.
  We'll use only campaign-given or logged royalty-free tracks.
- **No site scraping** beyond yt-dlp downloads.
- **Verdict:** safe to install for the split-screen test.

## Not audited yet (step 8, optional)
- vyralcontent/content-skills (viral-hooks), charlie947/social-media-skills (non-Apify parts).

## Content Rewards / Whop API
Content Rewards campaigns run on Whop "bounties". Whop's official API has `POST /bounty_submissions` and
`POST /bounty_submissions/{id}/submit`, but creating a submission needs a **user credential** (OAuth), not an
account API key. So link submission can be automated without scraping, after a Whop OAuth app is set up (later, step c).
Docs: https://docs.whop.com/api-reference/bounty-submissions/create-bounty-submission
