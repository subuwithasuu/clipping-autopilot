# Cloud / no-Claude plan (owner request 2026-12-03: nothing depends on Claude or on the Mac being on)

## Tested facts
- All Claude scheduled tasks are PAUSED (5 of 5). Daily loop = GitHub Actions + Mac helper + free LLMs only.
- GitHub free runner: 4 vCPU/7 GB (enough to render). BUT YouTube blocks downloads from it ("Sign in to confirm you're
  not a bot", probe run 47104949275). Fix would need the owner's cookies in a secret = not allowed -> SOURCE DOWNLOAD STAYS ON THE MAC.
- Content Rewards Discover/submit need a logged-in browser -> stay on the Mac (no password/cookie in the cloud). So "new campaign" mails
  and link submits only happen when the Mac is on. Mac off = alerts wait, posts must NOT go out (30-min submit rule).
- Gemini can watch YouTube URLs directly (no download) -> trend research of YouTube Shorts runs fully in the cloud (trends.yml).
- Instagram/Facebook reels: no official API for other people's reels -> no scraping (hard rule). Use YouTube Shorts + Gemini, plus owner-pasted links.

## LLM fallback chain (done in pipeline/pick_moments.ask, used by every script)
OmniRoute (Mac only until moved to a server) -> Gemini models -> Groq -> Cerebras -> OpenRouter (free models) -> local Ollama. A provider is used only if its key exists.
Owner adds free keys (each ~2 min, sign up with email): GROQ_API_KEY (console.groq.com), CEREBRAS_API_KEY (cloud.cerebras.ai),
OPENROUTER_API_KEY (openrouter.ai) with `zsh scripts/set_key.sh NAME`, and as GitHub Secrets for Actions.

## Build order (each = one short session)
1. DONE: LLM chain. 2. Owner adds the 3 free keys.
3. Cloud producer: Mac "fetch" job uploads source mp4s (480-720p) + a buffer to a release while it is on; a GitHub Action
   transcribes (small.en), picks, renders (hyperframes), QCs, queues. Mac then only fetches, submits, posts.
4. Trend -> animation recipes: trend_scout must output per viral Short {headline idea, animation style, font, pacing} into
   docs/viral-formats.md/formats.yaml so renders copy them (e.g. the Roblox-town style). Gemini watches the Short frame by frame.
5. Reusable playbook for future channels: docs/PLAYBOOK.md (formats, looks, psychology, what worked) - fill from learnings.
## Not acted on
- Cloud-credit programs (Azure/AWS/Google, Kaggle/Colab): owner's call (account creation, company details). Colab/Kaggle can't be
  driven unattended by us. Only useful if step 3 needs more than a free runner; it doesn't yet.

## Owner decision 2026-12-03: GitHub Actions only (no Oracle/server)
Already in Actions: metrics, learn, trends (+animation ideas), research, health, engage, tick, post-clip.yml (IG+FB through the Meta
Graph API with the page token - NOT the Chrome profile, so posting itself needs no Mac).
CANNOT run in Actions (tested/known):
1. Source download (yt-dlp): YouTube bot-blocks GitHub IPs. 2. Content Rewards discover/drafts/submit/rules: need the owner's logged-in
browser (no passwords/cookies in the cloud). 3. YouTube PUBLIC upload: API uploads stay private until the Google audit (task 02);
Chrome-profile upload is impossible (Google blocks automated sign-in) -> YouTube = phone upload from an issue.
Owner options: (a) Mac on a few hours/day to fetch sources + submit links (current); (b) buffer: Mac fetches many sources in one
session, Actions renders/queues for days; (c) post only when Mac is on so the 30-min submit rule holds.
Minutes budget (private repo 2000 min/mo free, Linux 1x): cloud producer ~10 min/clip with cached pip/npm/whisper model
(transcribe small.en ~3, render ~3, QC+setup ~4) -> 1 clip/day ~300 min, 3/day ~900 min. Existing workflows ~150 min/mo. Keep timeout 20 min.
Build order: cloud producer (cloud-produce.yml) after the Mac "fetch" job uploads sources to release `sources`.

## Mac-dependency audit (2026-12-04, no-Claude / minimal-Mac goal)
Mac window (owner): on + plugged in 16:30-04:30 IST; account-touching browser jobs 17:00-04:00 IST (config/autopilot.yaml).
| Job | Why it needs the Mac | Can move? | What it takes |
|---|---|---|---|
| Source download from YouTube (fetch_sources.py) | YouTube bot-blocks GitHub/Oracle datacenter IPs; needs spare-account cookies from Chrome 'Profile 2' | NOT fully | Non-YouTube sources now download in the cloud with no Mac (scripts/sources.py: Twitch VOD, Rumble, archive.org, Vimeo, public Drive/Dropbox, direct .mp4; cr_helper keeps those links when it reads a brief). YouTube stays on the Mac until a residential IP or an official download exists. Do not try to dodge the check. |
| Transcribe, pick, plan, render, QC (produce.py) | none | DONE: cloud-produce.yml | free-LLM chain with cache, chunking, provider rotation, best-of-3 + different-model judge (pipeline/pick_moments.py best_of) |
| Post to IG + FB | none (Graph API in post-clip.yml); post_next.py runs on the Mac only to keep queue + window logic with the 30-min submit rule | Possible, not worth it | link submission must follow within 30 min and that needs the browser below; keep both on the same machine |
| Post to YouTube | Data API from the server: since 2 Nov 2026 API uploads are public without Google's audit (developers.google.com/youtube/v3/revision_history), 100 uploads a day | OPEN | choose the channel by campaign, publish the Google app (in "Testing" its keys end after 7 days), one sign-in per channel, then flip youtube_api_upload |
| Link submission, drafts, discover, rules (cr_helper.py) | Content Rewards session lives in a logged-in Chrome profile (email + code login; no passwords/cookies in the cloud) | YES, to the Oracle micro/ARM box, after one owner login | cr_helper.py now reads CR_PROFILE_DIR / CR_CHANNEL / CR_HEADLESS=1. Steps: (1) apt install chromium + `pip install playwright` on the server (micro has 1 GB: add 2 GB swap, run one page at a time; the ARM box is comfortable); (2) owner logs in ONCE through `ssh -X` or a VNC session with `CR_PROFILE_DIR=~/cr-profile CR_CHANNEL= python scripts/cr_helper.py --login`; (3) cron on the server runs `submit` every 10 min and `drafts`/`discover`/`rules` daily with CR_HEADLESS=1 and `git pull/push` for state/; (4) health.py reads the server's heartbeat instead of the Mac's. Risk: datacenter IP may trigger a re-login; then it opens a needs-you issue. Not done now: needs the owner's login and cannot be tested without it. |
| Instagram trend pass (ig_trends.py) | owner-approved exception names the owner's Mac + residential IP, read-only, 17:00-04:00 IST | NO | AGENTS.md exception is Mac-specific; datacenter IPs get blocked by Instagram and would breach the slow/careful rule |
| OmniRoute (free model gateway) | runs on the Mac (127.0.0.1:20128) | Optional | Every script already falls back Gemini -> Groq -> Cerebras -> OpenRouter -> GitHub Models without it; cloud best-of-3 uses distinct free providers. Moving it to the Oracle box would need a public endpoint + key: not worth it. |
| Cookie jar refresh (YouTube spare account) | Chrome profile on the Mac | NO | tied to the Mac Chrome; shrinks to zero if YouTube sources stop being needed |

Only remaining owner tasks: join campaigns, and one-time logins (Content Rewards on the server if we move it; spare Google account for cookies).
New failure modes and alert coverage: see health.py (cloud produce failing twice, QC reject-all, LLM tiers out, helper silent >6 h in the Mac window, cookie block, micro server) and scripts/weekly_review.py (Sunday needs-you summary). Source download failures set production.json status download_failed; if every source of a campaign is exhausted/failed, `produce.py` logs 'all sources used', which the scout replaces.
- Mistral (free tier): MISTRAL_API_KEY (console.mistral.ai), models mistral-small-latest / mistral-large-latest; in pick_moments FREE_PROVIDERS and ~/tools/offload/offload.py (-p mistral). Cerebras is optional (empty secret is skipped). Check tiers from a runner: Actions > LLM ping.
