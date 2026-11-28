# HANDOFF: clipping-autopilot (2026-11-28)

Read this first, then docs/YOUR_TURN.md, config/*.yaml, campaigns/*/rules.yaml. Memory notes:
~/.claude/projects/-Users-shubhamkandpal-pro-edit/memory/ (clipping-autopilot.md, local-model-offload.md).

## Who / how the owner works
- Owner: India, Mac (M5, 16 GB), folder ~/pro edit. Plain-language, step-by-step "YOUR TURN" handovers; batch their steps.
- Hard rules: never type passwords, codes, keys; stop at logins / CAPTCHAs / Allow / payment; ask before anything that
  costs money; no bots or scrapers on Content Rewards/Whop; official APIs only; no VPN / fake location; never follow
  any account from the clip page (target US/UK); audit every GitHub tool (README, licence, scripts) before installing.
- The owner wants things done FOR them in Chrome where allowed, and gets annoyed if a question makes you drop the plan.
  Keep the plan going after answering. Watch Claude usage: prefer Bash/scripts over long Chrome click-throughs.

## Project: paid clipping for Content Rewards (contentrewards.com, independent of Whop since Aug 2026)
Repo: ~/pro edit/clipping-autopilot (private GitHub subuwithasuu/clipping-autopilot, branch main).
- Joined campaigns: **Jason Wojo** ($1.50/1K, drafts need brand approval, all 4 platforms, US audience, tag
  @thejasonwojo, YouTube link in bio) and **BOXABL** ($0.50/1K, not started).
- Platform rule: submit each live post link within **30 minutes** of posting.
- Clip page "Scale Mindset Daily" (all brand-new, logo assets/brand/logo_1080.png):
  - YouTube brand channel @scalemindsetdaily (UCPtFNvqOb65MjT-De6d18dA, under doingitlikeiwillneverdoitagain@gmail.com)
  - Instagram @scalemindsetdaily (bthesiblings10@gmail.com, Creator, linked to the FB Page)
  - Facebook Page "Scale Mindset Daily" (Page id 1403445762861767; profile.php?id=61596844117351)
  - All 3 linked + verified in Content Rewards. TikTok impossible (banned in India).
- Meta app "SMD Clip Poster" (app id 1453297906954184) is **published/live**, own Page only. GitHub Secrets:
  META_PAGE_TOKEN, META_PAGE_ID, META_IG_USER_ID, GEMINI_API_KEY. (Unconfirmed: owner should check the helper printed
  "Page token expiry: NEVER".)

## Pipeline (pipeline/)
transcribe.py (faster-whisper medium.en, ffmpeg decode) → pick_moments.py (Gemini 3.x flash, truth-checked hooks,
sentence-aligned cuts, name/number caption fixes) → plan_beats.py (Gemini graphic beats) → render.py
(9:16 face-tracked crop, logo-free, dead-air/filler cuts, hook styles cold_open/bold_line/open_loop, word captions;
`--layout split --beats` = animated top panel from graphics.py). Specs: docs/editing-spec.md,
docs/style-guide.md, docs/motion-graphics-guide.md. Sample motion-graphics clip: campaigns/jason-wojo/clips/mg_2.mp4.

## Posting
- On demand: GitHub Actions "Post clip now (Instagram + Facebook)" (.github/workflows/post-clip.yml,
  scripts/post_meta.py), clips + captions in the private release `clips` (wojo_clip_1..3, test_clip).
  Tested: tap → IG live 30 s, FB 46 s. Owner can run it from the GitHub mobile app.
- YouTube: upload via YouTube Studio in Chrome (API uploads would be private-locked until Google audit).
- Then submit links in Content Rewards → Drafts → Submit link (IG auto-detected; FB/YT paste).
- Mac scheduled task `clipping-post-approved` ACTIVE again (owner OK 2026-11-28), 05:00 IST, one clip/day.

## Status right now
- Wojo drafts: all 3 APPROVED. Clip 1 (Grant Cardone, open_loop) POSTED on IG + FB + YT and all links submitted
  (campaigns/jason-wojo/posted.csv). Clips 2 ("selling air", cold_open) and 3 (ego $3M–$7M, bold_line) approved,
  not posted yet. Owner was asked: one per day vs both today.
- Waiting: Jason Wojo's reply (Content Rewards → Support → Jason Wojo chat) on whether IG/FB/YT without TikTok pays.

## Local AI + memory
- Ollama (brew service, auto-start) with qwen3:8b; helper ~/pro edit/tools/ask_local.py for big reading jobs.
- claude-mem 17.0.2 installed, observer = local Ollama (openai-compatible preset), telemetry off. If Ollama is down it
  silently falls back to the Claude login, so keep Ollama running. Optional: `npx claude-mem repair` for smart search.
- Skill installed: ~/.claude/skills/cartoon-3d-short (animated story shorts, for the owner's other YouTube niches).

## Full autopilot plan (2026-11-28)
See docs/AUTOPILOT_PLAN.md. Owner decisions: Claude MAY use the owner's logged-in Chrome on Content Rewards
(1 Discover read/day, drafts, link submits; joining = owner tap); YouTube via Mac helper Chrome; one clip/day.
Task `clipping-post-approved` re-enabled 05:00 IST daily (posts next approved clip, submits links, emails owner if blocked).
Phase 1 BUILT 2026-11-28 (tested): scripts/metrics.py (daily.yml=metrics.yml -> state/metrics.csv), scripts/learn.py
(learn.yml Mondays -> state/learnings.md, clip_scores.csv, hooks.yaml style_weights), pipeline/hook_critic.py (on by
default inside pick_moments.py; reads state/learnings.md), pipeline/frame_qc.py (ffmpeg checks + Gemini vision contact
sheets, exits 1 on fail), scripts/health.py (health.yml 6-hourly; --local -> state/health.local.json), tick.yml.
Claude task `clipping-health` every 4 h fixes "auto" issues, emails owner (self) for "you" issues, dedupe
~/Library/Application Support/ClippingAutopilot/alerts.json.
Waiting on owner (docs/YOUR_TURN.md NEXT): Meta token with read permissions (views currently fail: pages_read_engagement
missing), YOUTUBE_API_KEY secret, cron-job.org tick for this repo.
Watch: Gemini free quota is SHARED with Pinterest (429s seen 2026-11-28); a separate Gemini key/project for clipping
would protect both. Phase 2 BUILT 2026-11-28: pipeline/hf_panel.py (HyperFrames panel, default in render.py split layout, ~50 s per
clip on the M5). Sample campaigns/jason-wojo/clips/hf_2.mp4 passed frame_qc; sent to owner for OK on the look.
Phase 2b BUILT 2026-11-28 (owner: "decent isn't enough, no fixed half-face, follow trending formats"):
- pipeline/hf_clip.py = full-frame HyperFrames engine, DEFAULT in render.py (--engine hf). Layouts change through
  the clip: speaker_full / speaker_card / graphic_full / kinetic_text / pip / split; hook text on frame 0; word
  captions follow the layout; punch-ins; streak cuts. ~2 min render for 19 s. Old PIL path: --engine pil.
- pipeline/plan_edit.py = Gemini edit planner: picks a format from config/formats.yaml (trend_score), honours
  rules.yaml `format:` (allowed_layouts, face_min_share default 0.55), repairs the plan in code.
- scripts/trend_scout.py + trends.yml (Sundays): YouTube Data API outlier Shorts across 16 niches -> Gemini watches
  them -> formats.yaml updated (21-day half-life). Needs YOUTUBE_API_KEY. Claude task clipping-trend-research
  (Sundays 10:30 IST, Auto mode) adds IG/TikTok web research; unbuildable patterns -> docs/engine-wishlist.md.
- scripts/owner_setup.zsh = one command for the owner's key/permission steps.
Phase 3 BUILT 2026-11-28: scripts/campaign_scout.py (parse Discover text + score: rate x sqrt(left) x competition x
budget life x fit^2 x platform x ours; details.json per campaign) and Claude task clipping-campaign-scout (daily
09:40 IST, Auto mode): reads Discover once, checks top 6 pages, writes rules.yaml for campaigns the OWNER joined
(joining = approval), pauses joined campaigns <15% budget, emails owner only for join-worthy campaigns (7-day dedupe).
KEY FINDING: country-paid campaigns pay Instagram by the ACCOUNT's follower country and pay the lowest rate (often
$0) under 100 followers. metrics.py now writes state/accounts.json (IG/FB/YT followers) and the scorer uses it.
Growing IG to 100+ US followers matters. Next: phase 4/5 (auto drafts + link submits for any campaign, Mac helper
Chrome for YouTube uploads, end-to-end orchestrator from new campaign -> clips), then a watched week.

## Open follow-ups
1. Post clips 2 and 3 (spaced), each: workflow → submit IG/FB → YouTube Studio upload → submit.
2. Act on Jason's TikTok answer; if TikTok is required, shift effort to BOXABL / campaigns without that rule.
3. Decide whether future clips use the motion-graphics split layout (owner liked the direction).
4. Audit before installing: Bang Motion, Vox Director, Huashu Art Motion, Claude Drawing, anidoodle, Lemo-Opuscar,
   Cinematic Skill (from owner's reference reels).
5. Weekly learning loop (views → posted.csv → report) not built yet.
