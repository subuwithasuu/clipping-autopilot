# Playbook: starting any new short-form channel (distilled from the clipping project, 2026-12-03)
Hand this to any agent (Claude, Hermes, Codex) with: "read docs/PLAYBOOK.md, then build the same system for <niche/platform>".
Detail lives in: docs/viral-formats.md (formats), docs/competitor-benchmark.md (rival teardown), docs/knowledge/ (psychology),
state/animation_ideas.json (viral animations), docs/MISTAKES.md (what not to repeat), docs/CLOUD_PLAN.md (where things can run).

## 1. Method (what the engine does, in order)
1. Find outliers: YouTube Data API, recent Shorts in the niche, rank by views / channel size. Also search rivals of our own campaign.
2. Have Gemini WATCH them (it accepts YouTube URLs, no download): format, first 2 s, hook mechanic, graphics style, caption style, cuts/10 s,
   sound, animation_idea (what moves + which spoken idea triggers it), headline formula, fonts/colours. = scripts/trend_scout.py.
3. Contrast each hit with the same channel's flop -> one reusable rule. Rule every contrast agreed on: the first 2 s must state a stake or
   a mystery, readable muted. Frame 0 must contain the person/subject, not a dark title card.
4. Merge into a format library with decay (21-day half-life) -> planner picks per clip; learn from our own views weekly (looks weighted per campaign).
5. Build each new animation as HTML/CSS/SVG motion (HyperFrames), seek-safe; never copy footage, rebuild the idea.

## 2. Style rules that held up
- Headline: 3-9 words, solid bar or banner held for the whole clip, 2-3 key words in a second colour, big condensed type (Anton), emoji ok.
- Captions: 1-3 words, ALL CAPS, the spoken word pops (yellow), numbers/money green. Cuts every 2-4 s (rivals 1.0-3.6 per 10 s). 13-45 s.
- Sound: rivals use a music bed + SFX on hits (our gap; needs royalty-free source and per-campaign rule check).
- Visuals over generic cards: screenshots, real photos, arrows/circles on the subject, a visual metaphor that grows with the spoken idea.

## 3. Operating rules
- One main session, HANDOFF.md + MISTAKES.md are the memory. Nothing may depend on Claude's limit or the owner's Mac being on.
- Free-LLM chain: Gemini -> Groq -> Cerebras -> OpenRouter -> local Ollama (pipeline/pick_moments.ask). Official APIs only; no scraping of IG/FB.
- Test the risky step on the real runner/page first (YouTube blocks GitHub IPs; Google blocks automated sign-in; Content Rewards needs a login).
- Never print/store secrets; owner sets them with scripts/set_key.sh and `gh secret set`.

## 4. New-channel checklist
Pick niche -> list 5 rival channels -> run trend_scout --urls on their top Shorts -> copy config/formats.yaml + LOOKS -> make accounts (owner) ->
set platform APIs (Meta Graph for IG/FB, YouTube API audit for uploads) -> one clip/day, learn weekly, keep a WRITTEN lesson list.

## 5. Mac availability window (owner, 2026-12-04)
Mac is on, plugged in, lid open 16:30-04:30 IST (config/autopilot.yaml `mac_on_ist`). Account-touching browser jobs (IG sweep, Content Rewards
Discover/scan, cookie YouTube fetches) run only 17:00-04:00 IST (`browser_jobs_ist`), throttled. Heavy clip-making: any time the power rule allows.
"Mac helper not seen" alerts only after >3 h without heartbeat inside the Mac window. Anything that needs the Mac must tolerate a gap of up to 12 h; prefer cloud.
Helpers: scripts/window.py.

## Owner's evening routine (set 2026-12-04)
- 16:30 IST: open the lid and plug in the charger. Nothing to type. The helper (launchd, every 30 min + 16:30/16:45) starts by itself, waits out any Wi-Fi drop with backoff and resumes the same run.
- 04:30 IST: the Mac may sleep. Account-touching browser jobs only run 17:00-04:00 IST.
- Emails come only from GitHub issues labelled `needs-you` (one per problem, closes itself when fixed): Mac offline/asleep, YouTube cookies expired, Content Rewards login expired, new campaign worth joining, Weekly review (Sundays).
- Instagram trend pass works without login (public pages, guest mode); logging in (`ig_trends.py --login`) is optional.
