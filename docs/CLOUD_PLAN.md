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
