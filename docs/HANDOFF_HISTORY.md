# HANDOFF history (moved out of HANDOFF.md 2026-12-18)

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

## Phase 4 + research brain + growth engine (2026-11-28/29) — BUILT, switched OFF until owner says go
- Master switches: config/autopilot.yaml (production / growth_build false; posting true). Owner flips them.
- scripts/produce.py: per active campaign (rules approved_by_owner true, not paused): yt-dlp campaign sources ->
  transcribe (names hint per campaign) -> pick_moments (now generic: reads `creator:` in rules) + critic -> render
  (HF engine, campaign `format:`) -> frame_qc (1 retry) -> state/draft_queue.json or post_queue.json. Buffer 4.
  Wojo + BOXABL rules now approved (owner joined), with creator + format sections (BOXABL: footage-first, 0.75).
- scripts/post_next.py: one due item (US window, caps, gap, never twice) -> release upload -> post-clip.yml
  (new `release` input) -> YouTube via scripts/youtube_upload.py (helper Chrome profile, --login once) -> posted.csv.
- Posting task v2 (queues, drafts, hourly 04:35-08:35 IST) is in docs/posting-task-v2.md: the auto-mode classifier
  BLOCKED updating the scheduled task (widens unattended posting) -> needs the owner's approval. v1 (05:00 daily,
  Wojo drafts.csv) still active; post_next skips anything already in posted.csv, so no double posts.
- scripts/mac_helper.py + install_mac_helper.sh (launchd com.scalemindsetdaily.cliphelper, NOT installed yet):
  pull, kick stale tick, produce, growth reels, YouTube login status, heartbeat state/mac_heartbeat.json.
- Growth engine (IG 100+ US followers): config/growth.yaml (enabled false), scripts/growth_reel.py (Gemini script +
  fact check, Kokoro voice ~/tools/kokoro, faceless HF render; --build-only dry run PASSED), scripts/engage.py +
  engage.yml (comment replies; needs instagram_manage_comments + pages_manage_engagement).
- Research brain: docs/knowledge/viewer-psychology-and-motion.md (+ motion-design refs) feeds plan_edit +
  hook_critic via pipeline/knowledge.py; scripts/research_brain.py + research.yml (Google Trends RSS + YouTube
  charts -> topic momentum state/topics.json; insights.md from all trend data); trend_scout hit-vs-flop contrasts;
  learn.py post-mortems of our flops; campaign_scout uses rising topics + config/pages.yaml (gaming page = planned,
  GTA/FaZe campaigns reported as opportunities).
- Tools: scripts/tool_scout.py (read-only audit -> docs/tool-registry.md). Installed after audit into ~/.claude/skills:
  motion-design (LottieFiles), anidoodle, huashu-art-motion, motionmaxxing, reanimate. Weekly research task now
  also scouts tools + adds research to the knowledge base.
- RELIABILITY: overnight 28->29 Nov all Mac tasks showed "waiting: no_connection" (Mac asleep/offline), so clip 2
  did not post at 05:00. Fix in owner_setup.zsh step "wake" (sudo pmset repeat wakeorpoweron 04:20) + cron-job.org.
- Owner's end-of-setup checklist: `zsh scripts/owner_setup.zsh` (meta perms incl. comments, YouTube key, own Gemini
  key, cron-job.org tick, Mac wake), `scripts/install_mac_helper.sh`, `.venv/bin/python scripts/youtube_upload.py
  --login`, approve posting task v2, click Run now once on clipping-health, then flip config/autopilot.yaml.

## No-Claude daily loop (2026-11-29) — BUILT (commit 6def544); was: make the daily loop run WITHOUT Claude usage
Owner's Claude Pro limits keep filling (5-h 100%, weekly 90%). Claude must only be the engineer, not in the daily loop.
Done today: Meta token with insights+comments (views read OK: clip1 IG 153), YOUTUBE_API_KEY, own GEMINI_API_KEY
(project "Clipping Autopilot"), cron-job.org job "clipping-autopilot tick" (hourly, test 204). Mac wake step was
in progress (owner_setup.zsh wake, needs owner's Mac password).
Build next (no Claude in the loop):
1. scripts/cr_helper.py (Playwright, own Chrome profile ~/Library/Application Support/ClippingAutopilot/chrome-cr,
   owner logs in once): submit live links right after post_next.py, upload drafts + read draft status, read
   Discover text daily (-> campaign_scout.py; Gemini fills details.json from campaign pages). Owner allowed
   Content Rewards browser automation 2026-11-28 (slow, person-like).
2. mac_helper.py runs post_next.py + cr_helper.py in the US window (so posting+submit = Python only).
3. Alerts without Claude: health.yml opens/updates a GitHub issue for "you" issues (GitHub emails the owner).
4. Gemini (free, own key) for all reasoning; Ollama qwen3:8b fallback when Gemini 429s.
5. Then cut Claude scheduled tasks to: weekly caretaker (fix code from health issues) + optional web research.
STATUS: built scripts/cr_helper.py (submit/drafts/discover/inspect, own profile chrome-cr, text/role selectors, debug
snapshots in state/cr_debug, "urgent" after 25 min), post_next.py -> state/submit_queue.json, mac_helper.py runs
post_and_submit + drafts + discover + health --local + alerts, scripts/alert_issues.py (health.yml + Mac; label
needs-you, assigned subuwithasuu), Ollama fallback in pick_moments.ask (tested). Selectors for Submit link / draft
upload are UNVERIFIED until the owner logs the helper in: run `cr_helper.py inspect` then fix. Owner one-time steps
DONE 2026-11-29 15:20: cr_helper logged in, Mac helper installed (com.scalemindsetdaily.cliphelper, first run OK),
wake 04:20 daily. YouTube helper login IMPOSSIBLE: Google blocks sign-in in automated Chrome; hiding automation was
(rightly) refused. YouTube = owner uploads from phone on alert, until the official API audit (prepare it next).

## 2026-11-29 late: gap 1 closed (joining = only owner step)
cr_helper.py rules (run hourly by mac_helper): finds joined campaigns on /c/campaigns without a rules.yaml, reads the
page, Gemini fills rules (creator, format, payout, sources, clip rules), approved_by_owner true, paused if no source
videos. Tested: logged in, 0 new (Wojo/BOXABL known); the write path is untested until the owner joins a new one.
Hermes: Gemini key in own project "Hermes"; gemini-flash-latest gave 503 (Google overload) -> use gemini-3.8-flash.
Next (Claude resets Thu): verify first live post+submit, upgrade graphics with installed skills, YouTube API audit.


## 2026-12-04 (main session, merged) — what changed
- Task 01 (graphics): new beats ranking/timeline/before_after/icon, perspective tilt, parallax, 70% exits (hf_panel.py). Annotation layer (step 4) still open.
- SELF-GROWING animations: scripts/grow_animations.py turns state/animation_ideas.json into pipeline/custom_beats/<slug>.json (LLM writes html/css/js,
  must render, not be blank, move, and draw more than text). hf_panel + planners load them automatically. Weekly grow.yml (Wed). Built: survival_race (headline overlap flaw: fix by hand), oxygen_gauge_alert failed validation (retries <=3).
- Self-written lessons: scripts/auto_lessons.py (weekly in learn.yml) appends to docs/MISTAKES.md from failed runs.
- Cloud produce: run 8 = 0 clips (Gemini quota out, Groq 429, Cerebras/OpenRouter secrets EMPTY); 429 retry added (11d557a); run 9 = 47314134103. cloud_production still false.
- IG sweep: research/ig-trends/sweep_2026-12-04.md (likes only; follower filter impossible; weak evidence).
- Oracle: oracle_grab.py restarted 15:4x (had died); ARM still "no capacity". ~/.gh_token for micro kick job still missing (owner).
- OWNER TODO: free Cerebras + OpenRouter keys -> gh secret set; ~/.gh_token on micro; join campaigns (only manual step).
- 2026-12-04 later: cloud run 9 made+QC-passed a boxabl clip (309 s render) -> cloud_production: true. BUG found+fixed: Save queues lost the queue entry
  (git add of 3 named files failed silently) -> now `git add -A state/`; clip boxabl_0Cdqs2Q1Vis_545 is orphaned in release `clips` (re-run recreates it, run 47319948100).
- New: annotate beat (hand-drawn circle/underline/arrow), pipeline/sound.py (synth whoosh+bed, only when rules music.mode=royalty_free; Wojo=none so silent),
  OPENROUTER_API_KEY secret set (Cerebras needs a card: skipped). survival_race beat removed (overlapped headline); grow retries with stage-overflow rule.
- NEXT: verify queue entry lands on main after run 47319948100; watch grow.yml first Wednesday run; arrows-on-speaker (benchmark gap 4) needs face tracking in hf_clip.
- 2026-12-04 evening: face_first now on clean_blue+pop_banner too (speaker on frame 0); sound profiles learned (state/sound_weights.json); grow.yml daily + visual_review.py (OpenRouter gemma-4 vision, 429s on free tier);
  custom beats survival_race + oxygen_gauge hand-built (free LLMs write thin beats; gate rejects them -> consider a stronger model for grow_animations when Gemini quota is back).
  OpenRouter free model ids changed (see pick_moments.FREE_PROVIDERS). Local full render test: 95 s, frame_qc PASS. Cloud run 47321215920 pending.
- 2026-12-04 ~17:35 IST: cloud runs 10-13 made 0 clips: picker starved of LLM quota (Gemini daily quota exhausted, Groq 429, OpenRouter slow) and a KeyError (fixed d... pick_moments tolerant of missing keys, fail-fast on quota, 90 s call cap).
  tick.yml will retry on its own once Gemini quota resets (cloud_production is true). Run 9's boxabl clip is orphaned in release `clips`.
  BLOCKER: Mac yt-dlp now says 'pass cookies' (YouTube bot check) for NEW sources; existing sources in release `sources` still work. Owner decision needed (own exported cookies file or manual source download).

## 2026-12-04 animation self-growth v2 (no Claude)
- Owner APPROVED recurring read-only Instagram trend viewing from the Mac (2026-12-04): scripts/ig_trends.py, own Chrome profile, weekly, inside browser window only, never likes/follows/comments. Owner must log in once: `.venv/bin/python scripts/ig_trends.py --login` (until then mac_helper skips it).
- Idea supply: scripts/scout_ideas.py (--youtube in trends.yml, --frames from ig_trends, --registry seeds from HyperFrames registry). Ideas append-only in state/animation_ideas.json, frames in state/refs/.
- Gate: scripts/grow_animations.py (lint, motion QC, free VLM score >= 7 and >= median; 3 attempts with feedback). pipeline/vlm.py = free VLM chain.
- Live learning: clips tagged with beats (render report -> queue item "beats"); learn.py -> state/beat_weights.json; pipeline/beat_stats.py filters retired custom beats, prefers winners, 10% exploration.

## 2026-12-04 night handoff (end of this Claude session; Claude budget <=20% of weekly limit from Thu 2026-12-10 01:30 IST)
- Weekly quota: config `weekly_clips: 22`, split per campaign by ranking score in scripts/produce.py (week_quota, state/produced.jsonl). 22/wk ~ 3.1/day vs posting cap 3/day/account (config/posting.yaml): raise to 4 only if every campaign's rules allow; 2nd account only with owner OK.
- UNPROVEN, check first (only open runs/state, no research): cloud-produce run 47374724118 (picker had 900 s LLM budget; need "done: N new clip(s)" with N>0 and the id in state/post_queue.json), grow run 47373753879 + local best-of-3 test (need a "built ..." line or rejection reasons; then check pipeline/custom_beats, state/beat_scores.json).
- Owner TODO: `.venv/bin/python scripts/ig_trends.py --login` (spare IG account) so the weekly read-only IG pass starts; join campaigns.
- Not built: best-of-N for hooks/plans (beats only); non-YouTube sources; weekly Claude review task (one short review/week: read state/health.json, open needs-you issues, state/diagnosis.md).
- Claude rule: bulk reading/drafting/code gen -> `python3 ~/tools/offload/offload.py ask ... -p omniroute -m cfp/moonshotai/kimi-k2.7-code`; everything recurring runs on GitHub cron / Mac helper / free LLMs.

