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
