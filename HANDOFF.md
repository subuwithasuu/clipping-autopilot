# 2026-12-10 HOOK/CTA SCENES (worker): kinetic cards (hook with duotone look, mid text, CTA) are now full photographic scenes with dim layer + camera drift (hf_clip.kt_env, no plain text cards). ANIM_LOOP gate PASS (motion 0.955, hook ratio 1.84, dead air 0.54). Sheet: work/gap/ours7.jpg (local). Open: shadows under objects / matched light, presenter small, effect hooks beyond duotone, judge scores need quota.

# 2026-12-10 21:00 IST (worker): run 48577342620 green but SKIPPED (quota). Local ANIM_LOOP with Edge voice, photographic scenes, glossy objects, no debug tag: reel_gate PASS (motion 0.91, hook ratio 1.59, dead air 0.54 after trimming the neural voice silence). Sheet viewed: premium vs before (work/gap/ours5.jpg local). Awaiting quota for judge scores; next forced run only at ~05:30 IST.

# 2026-12-10 CAMPAIGN CLIP PATH (worker): standard = campaign source audio only, no TTS (Kokoro/Edge are used ONLY in scripts/growth_reel.py; grep: render.py/hf_clip.py have no TTS). Audio proof earlier: output windows correlate 0.98-0.999 with the source speech (work/proof, synthetic source). pick_moments prompt now explicitly prefers punchline/conflict moments and ends on the payoff (it already scores surprise/quotable/payoff).

# 2026-12-10 VOICE (worker): OWNER TYPED approval for Edge TTS Andrew (growth only, fallback until a human voice is found): recorded in AGENTS.md; growth.yaml voice.engine=edge; growth_reel.voice_edge (4 retries, endpoint flaky, falls back to Kokoro); edge-tts added to growth-reel.yml pip line. Local test ok (work/voice_ab/G_edge_andrew.wav). Not yet run in a cloud reel. Still looking for a free HUMAN recording option (none found yet).

# 2026-12-10 20:10 IST (worker): run 48569816669 green but SKIPPED (quota still out). Edge-tts NOT wired: AGENTS.md official-APIs-only; only the owner's own typed approval counts (peer message is not it). Growth voice stays Kokoro until the owner types the approval or provides a human recording. Latest sheets (local): work/gap/ours_vs_ref2.jpg, work/gap/ours4.jpg.

# 2026-12-10 FORMAT FINDER (worker): scripts/format_finder.py (YouTube API): clusters top Shorts per campaign (Parrot) + growth niche by hook type/length/emoji, ranks by median views/day -> state/formats/<slug>.md, weekly in campaign-scout.yml. IG/TikTok not covered (no official public search). VOICE (owner C) NOT built: F5-TTS weights are CC-BY-NC (non-commercial: unusable for monetised content), edge-tts = unofficial Microsoft endpoint (AGENTS.md official-only: needs owner's typed OK), ElevenLabs paid. Options left: owner records own VO, or LibriVox/Common Voice direct reads (not cloning), owner decides.

# 2026-12-10 REALISM (worker, owner P1 A): objects re-rendered in Cycles with Poly Haven CC0 HDRI, bevels, clearcoat (glossy, reflective); scene backdrops are now PHOTOGRAPHIC Poly Haven CC0 HDRI renders (scripts/blender/hdri_scenes.py; hdri2 map: city modern_buildings_2, skyline shanghai_bund, office cinema_lobby, server empty_warehouse_01, factory autoshop_01, stage venice_sunset, space satara_night, circuit dresden_station_night), near layers transparent (old blocky ones in work/assets3d/scenes_old). Licences in asset_sources.json. Sheet viewed once: premium next to before; gate PASS. Open: presenter too small/ghostly, generic arrow object2, scenes not yet scored by judge (quota). 4 new refs (Dgujeppo.. etc) were ALREADY analysed by the Mac helper: archival cutout / photo-collage styles, not realistic 3D (state/styles/ref-*.json).

# 2026-12-10 MOONBASE blocked (worker): Kenney Space Kit FBX (via mirror) are ASCII FBX = Blender 5 cannot import; no assimp/FBX2glTF installed (installing a converter = tool audit first: scripts/tool_scout.py, owner rule). scenes.py moonbase()/putf() kept but not registered in SC. Quaternius people (binary FBX) work.

# 2026-12-10 PRESENTER (worker): human presenter sprites h_wave/think/cheer/shock/confident/stand from Quaternius CC0 posed people (FBX -> Blender, alpha fix) replace the bean mascot by default (MASCOT=bean to revert); depth cues (soft far layer, dust, light rays). Gate PASS; free-VLM vs ref2 3->6/10 (noisy). Sheet: work/gap/ours_vs_ref2.jpg (local). Faceless mannequin look; remaining gaps: scene fidelity, effect-world hook.

# 2026-12-10 ANIM LOOP (worker): ANIM_LOOP=work/growth/<stamp> .venv/bin/python scripts/growth_reel.py = zero-LLM re-render of a stored script+plan (no preview gate, no scoring, no queue). Real-path reel_gate: hook spike strengthened (hook ratio 0.12->0.62->1.86) PASS; note another session's review commit 7ede1d4 restricted the spike to 'scene' sections, which skipped the kinetic hook (kt0): reverted to earliest section of any kind. Free-VLM vs ref2 sheet (work/gap/ours_vs_ref2.jpg, local, ref frames not committed): 'not same league', top gaps = presenter/avatar, cinematic environment fidelity vs flat neon grids, heavy bottom captions. FIXED: captions scaled to 0.8/0.78, default scene order city>skyline>space>stage (neon grid scenes last). Still open: presenter/human anchor, scene fidelity. No local vision model installed (ollama has only qwen3:8b).

# 2026-12-10 P1/P2 (worker): P1: run 48555733749 green but SKIPPED (all free LLM tiers out; mistral 402). Not proven. Pushed while waiting: script prompt demands named company + exact figure + year + non-cliche mechanism; 3D block raised 90 px off caption zone. Cloud retry at next quota window (~05:30 IST), one reel at a time. P2: format_follow = existing look headline_bar (bold title bar above framed speaker, word-highlight captions) + explainer_cutaways graphics; render.py --look headline_bar on proof clip = gate PASS (motion 3.58, hook ratio 0.98). b-roll/music slot NOT built (policy: campaign-supplied or CC0 only).

# 2026-12-10 FORMATS (worker): cr_helper.py formats (read-only, text+counts, owner's CR session, ran 18:51 IST inside window): only jason-wojo has 'Formats to follow' (Picked by Jason Wojo, 'Watch all 6'; viewer videos 9:16, 14 s and 16 s); boxabl/dulude/stylit pages show none. state/format_to_follow/*.md. NOT done: format_follow template (split layout + title bar exists in hf_clip: reuse), frame stats of the 6 examples, b-roll/music (policy: only campaign-supplied or CC0/royalty-free, log in asset_sources.json, no copyrighted songs/movies), A/B in view_targets.

# 2026-12-10 CAMPAIGN SCOUT (worker): scripts/campaign_scout.py + config/campaign_scout.json + weekly workflow campaign-scout.yml (YouTube Data API v3 only, key already a secret; no Claude). Parrot top 10 in state/campaign_scout/*.md: best = High Stakes 20.5k views (~$31 at $1.5/1k) => YouTube clips earn <=~$31, top clippers' $250 clips must be IG/TikTok (not scouted: no official public search; scraping = not approved in AGENTS.md). NOT done: feeding competitor Shorts into ref_intake (needs downloading third-party YouTube videos: not covered by owner exceptions, owner decides; metadata-only used). Only Parrot configured; add other campaigns' markers to the json.

# 2026-12-10 AUDIT (worker): scripts/audit_submissions.py + health check 'unsubmitted-links': 5 posted links never submitted: wojo_clip_1 IG/FB/YT (never queued; may have been submitted by hand, check CR Submissions page) and boxabl YT x2 (cr submit failed, = #24/#25 owner paste). IG/FB for clips 2,3 + boxabl show 'exists' = submitted. boxabl: public list 12-10 shows OPEN, $140.7k left, joined:true (cannot see owner's Active tab offline: owner/Mac window 17:00 IST+ check; do NOT close #24/#25 on a guess). Parrot: discover list says joined:false (coordinator says joined) -> owner confirm. CR multi-link counting: unknown, needs the CR page in the Mac window. view_targets now prints platform lead.

# 2026-12-10 LOCAL REEL (worker): LLM_LOCAL_ONLY=1 (Ollama qwen3:8b, no cloud quota) growth reel growth_20261210-1106 queued: script 5.6 (hook 4, original 4; local writer weak), anim 7.5 (3D overlap with caption zone), reel_gate FAIL hook ratio 0.11. ROOT CAUSE: hook spike targeted #s0 but first section is not always s0 -> now targets the earliest-starting section (local gate hook ratio 1.6 pass). 5 missing ref mp4 = IG downloads that redirect to login (ref_done.json 'download failed'): owner drops them, not worked around. Cloud retry: one reel at next quota window.

# 2026-12-10 TEMPLATES (worker): 8 scene templates now (city[Kenney day town], skyline[night, risk/fail topics], circuit, server, stage, space, office, factory), each = far+near parallax layers + camera push/pan/drift + hook look + mascot poses + object slots via scene_plan JSON. Gate calibrated on 74 refs (only 74 mp4 on Mac). Voice A/B page work/voice_ab/index.html (local, owner listens; edge-tts NOT used: unofficial endpoint, needs owner OK). Waiting on LLM quota for the next scored reel (one at a time).

# 2026-12-10 QUOTA (worker): forced growth runs drained free LLM tiers (Gemini 429 RESOURCE_EXHAUSTED, Groq 429): run 48529472685 green but SKIPPED. Stopped batch gb3 to stop burning quota; retry-twice guard in growth-reel.yml. No more forced runs until quota resets (next daily cycle / learn-cycle). Mascot idle anim + scene grading + hook spike pushed, untested in cloud. Scored reels so far: 7.94/7.75 (48518063446).

# 2026-12-10 CLIP PROOF (worker): campaign-style clip rendered end to end via pipeline/render.py (synthetic source: macOS say voice + testsrc video, Groq transcript; work/proof, not committed): format explainer_cutaways, 6 pieces, 18.5 s, 11.6 MB, exit 0. Audio check: cross-correlation of 2 s output windows vs source audio = 0.98-0.999 on 4/6 windows (0.72/0.79 on windows spanning cut joins/cold-open repeat); output audio is the source speech (AAC re-encode, no TTS/voice swap). 3D bind found 0 graphic_full cutaways in this plan (path runs, objects not exercised). Also: view_targets.py in learn-cycle; script total now excludes loopback; run 48527071303 green but SKIPPED (LLM overload) = not proven; batch /tmp/gb3.sh = 3 more forced runs.

# 2026-12-10 ITER (worker): run 48518063446 (template #1 full path, success): script 7.94 (payoff 8.0, hook 8.0, loop 8.0, weakest specific/original 7), anim 7.75 (caption boxes cramped), reel_gate FAIL (hook motion ratio 0.22, 0.6 s floor 0.088). FIX: hook whip-zoom+shake in first 1.4 s (local hook ratio 0.22->1.64, gate pass), scene grading + vignette, mascot cap 40%. Next run to verify. Free-VLM look scores noisy (4-6) on sheets: weak = low-fi 3D models/flat materials.

# 2026-12-10 TEMPLATE #1 (worker): pipeline/scene_plan.py = free-LLM per-beat JSON {scene,objects,mascot_pose,camera,look} validated vs fixed sets, safe fallback; hf_panel: camera push/pan/drift + look overlays (halftone/glitch/thermal/duotone, hook+punch beats only). Wired in growth_reel. Local 5-beat reel: gate PASS, free-VLM 6/10 (weak: flat lighting/materials, stiff mascot). Sheet state/anim_gap/template1_plan.jpg. Next: lighting/material polish on scenes+objects, mascot idle anim, then more scenes.

# 2026-12-10 REEL GATE (worker): no hard-cut gate; thresholds = p10 (dead air p90) over 74 ref reels: motion_mean>=0.689, 0.6s-window floor>=0.116, motion events/s>=0.20, hook ratio>=0.51, static 1s windows<=1, dead air<=0.76 s (state/gate_thresholds.json, gate_refs.json). Advisory in growth_reel; our local 3D reel passes all.

# 2026-12-10 PACKS (worker): context/credit rules adopted (no HANDOFF cat, no self image reads: scripts/vlm_look.py = free-VLM verdict only). Kenney Starter-Kit-City-Builder GLBs (MIT repo / CC0 assets; logged state/asset_sources.json, cached work/packs, not committed) now build the city scene (scenes.py town()): VLM score 3 -> 6 after adding sun light; all 7 scenes re-rendered with sun, packed to assets/scenes. NOT done: Quaternius/Open Peeps mascots (no scriptable direct links found, GitHub mirrors only), gl-transitions/HyperFrames registry effect worlds, Forma, script report, campaign render proof.

# 2026-12-10 GAP + MASCOT (worker): state/anim_gap.md (free VLM art-director vs ref A/B): league FAR; top 3: no character/human anchor, low visual complexity/environment scale, plain captions (no HUD/callouts). FIXED: 5-pose cartoon mascot (m_wave/point/cheer/think/shrug, Blender, pose by emotion words) on ~40% of beats, slides in left, bobs; HUD tag '// SCENE / OBJECT' + boxed caption with accent bar; scenes+object+2nd object already in. Sheet: state/anim_gap/scenes_mascot_hud.jpg (visibly closer, still low-poly vs ref A's illustrated polish; effect-worlds ref B not built). Anim scores so far (all weakest = motion): 4.5, 8.0, 6.5, 7.0, 7.25, 7.25 (pre-scene). Batch gb2 (8 forced runs) running; first scenes run 48501685750 failed gate (number split bug, fixed). Pending: score of scenes+mascot reels, campaign clip render proof (render.py only syntax-checked), script payoff prompt, playbook, voice, Forma.

# 2026-12-10 SCOUT + ENGINE AUDIT (worker): campaign scout went silent Dec 3-10 because cr_helper discover failed (page has two <main>; fixed by coordinator f7c7879, discover.txt + ranking-2026-12-10 written 13:51 IST). NOW GUARDED: mac_helper.discover_daily returns 'FAILED rc=..: <stderr last line>' instead of '-'; health.py check `scout` opens a needs-you issue when the newest state/campaigns/ranking-<date>.md is > 36 h old (uses the file-name date in CI). Trends workflow re-ran green 2026-12-10 08:18 UTC. learn_cycle status line now includes discoveries (+recipes, +ideas, trend topics, campaign ranking date). ENGINE PATHS: every reel/clip goes through hf_clip.build -> hf_panel.apply_palette (colour, gradient, punch/push-in, parallax): growth reels AND campaign clips (render.py). 3D objects+scenes: growth beats (all graphic beats) and campaign clips' graphic_full cutaways (new in render.py); face/pip/split graphics unchanged. The new-campaign mail/issue itself (campaign_scout score + mail) NOT confirmed end to end: next Mac window (>= 17:00 IST) check that a new campaign in ranking-2026-12-10 vs 12-03 produces an issue.

# 2026-12-10 SCENES (worker): scripts/blender/scenes.py -> 7 Blender environment scenes (city, circuit, server, stage, space, office, factory), each far (jpg) + near (transparent png) layers 720x1280 -> assets/scenes (1.5 MB, own geometry). obj3d beats now carry scene (by meaning, avoiding repeats) + object + 2nd object; mascot (person/pointer) on ~40% of beats; parallax (far push-in, near faster), caption in a dark box. Local sheet: state/anim_gap/obj3d_scenes.jpg (real depth/grid/skyline; fits refs better than a lone object). Cloud run 48501685750 (first with scenes+mascot, hf_clip path) running >30 min in 'Build reel': check it is not a hang from heavier assets; score pending. Todo order from coordinator: effect-world looks (halftone/duotone/glitch), script report, playbook, voice listening, offline batch of 10 reels.

# 2026-12-10 ITERATION 6 (3D): growth_20261210-0546 (run 48481925713, first reel with Blender 3D objects on 8/8 beats): script 7.17 (payoff 4: 'last line must answer the hook'), anim 7.25 (5 hue families; QC retry with another recipe worked); scorer fix asked: 'smoother lighting, soft shadows, continuous camera movement'. Then obj3d v2 (state/anim_gap/obj3d_v2.jpg): face-on sway instead of full spin (no edge-on coin), 2nd object per beat (coin+arrow, chip+bars), small captions, years -> clock. Coordinator's remaining diffs vs refs: environment scenes (city/circuit/server/stage), mascot in ~40% of beats, effect-world hooks, anim_gap.md comparison. Rolling avg (3 queued reels): script 7.2, anim 6.9. Target >8 both NOT met. Forma experiment: not started (Blender stays primary; check its licence before vendoring).

# 2026-12-10 3D OBJECTS (worker, usage limit hit): scripts/blender/factory.py renders 23 own-generated low-poly objects (chip, coin, stack, tower, rocket, globe, gear, bulb, shield, lock, trophy, arrow, clock, heart, question, brain, phone, laptop, factory, satellite, person, pointer, chart) as 16-frame transparent turntables; scripts/blender/pack.py -> assets/obj3d/*.png (4x4 sprite sheets, 13 MB, committed, own geometry) + index.json (208 keywords). New beat type `obj3d` in hf_panel (pop-in, sprite turntable, float, shadow, caption above the safe zone; scene hue-rotate cancelled on the object). pipeline/obj3d.bind() maps keywords/numbers to objects in growth_reel (summary line '3D objects on n/m graphic beats'). Local proof: state/anim_gap/obj3d_first.jpg, obj3d_kit.jpg (5 beats, each with a 3D object, multi-colour bg). NOT PROVEN: cloud growth run 48481925713 (first with 3D) was still in progress; no anim/script score for a 3D reel yet; refs comparison (state/anim_gap.md), mascot poses, effect-world beats, asset library, script report, A/B re-test, voice choice, #26/#17/#51 all still open. 3D objects are static-shape turntables (no per-noun scenes yet).

# 2026-12-10 SCRIPT SCORE LOOP (worker): pipeline/script_score.py (free LLM judge: hook, open_loop, specificity, payoff, originality vs bible structures; pacing computed 4-8 words/line; total = mean of 6; log state/script_scores.json). growth_reel now writes 5 candidates, judges each, takes the best; if best < 8 a second round of 5 gets the judge's fix; fact check runs best-first. Judge sanity check on the 2 A/B scripts: 5.0 and 7.02 (hook 4/8, originality 3/4: it is harsh and discriminates). Each growth run now prints 'script score X/10' + 'animation score Y/10' in its job summary: ITERATION TABLE below (before/after) is filled from those. Stop condition (4 consecutive reels with BOTH > 8) NOT yet met.
ITERATIONS:
| # | reel/run | script | anim | weakest | fix tried | next |
|---|---|---|---|---|---|---|
| 1 | run 48476486479 (hyphen caption) | 7.17 | not queued: frame QC fail ('PRE -INSTALLED') | - | words_of merges whisper hyphen splits | - |
| 2 | run 48477531648 | 5.05 (identical cached drafts, 'Why' hooks) | QC fail (garbled counter) | script hook/originality | per-draft ANGLE (cache gave 3 identical drafts), 4-8 word lines, judge fix = words only | 7.0 |
| 3 | run 48478421928 | 7.0 (pacing 10) | QC fail (caption in bottom 20%, VLM flake) | payoff 5 | QC fail -> one re-render with another recipe; round 2 rewrites best draft | 7.33 |
| 4 | growth_20261210-0524 (run 48479115536) | 7.33 | 6.5 (style ref-fDedej7cjpIf, 4 hue families) | motion ('static icons, no easing curves') | bible motion in apply_palette: zoom punch 1.10->1 per scene + slow push-in 1->1.05 (frame sheet work/colour/sheet3.png: visible); year '2,020' -> '2020', 'Year2020' nbsp fix | pending |
| 5 | growth_20261210-0530 (run 48479844120, before the motion commit) | 7.33 | 7.0 (ref-6rNkFGbzBd4, 4 hue families) | motion ('abrupt hard cuts between text blocks, add power2.out transitions') | next runs carry zoom punch/push-in | pending |
Rolling average (2 queued reels): script 7.33, anim 6.75. Target >8 both: NOT met.

# 2026-12-10 VOICE + PLAYBOOK (worker): A/B n=5 (rows now in state/ab_rows/): playbook OFF 7.05 vs ON 6.0, ON lower in 5/5 pairs (colour engine lifted both: before it was 5.9 vs 5.4). So the playbook text HURT: default is now OFF (PLAYBOOK_ON=1 enables); ON arm = lean variant (5 bible rules, <=130 chars each); 5 re-test A/B runs dispatched. anim_score prompt now judges faceless AND speaker-led/mixed reels (does not penalise real faces). One growth reel with the colour engine scored 8.0/10 (growth_20261210-0442, ref-fDa0DayIpsie) vs 4.5 before: 1 reel, avg>8 over 4 NOT yet proven. VOICE: growth_reel.voice() now has human pacing (phrase split at commas, 0.22 s comma / 0.38 s sentence pauses, question beat, speed jitter +-0.04, falling last phrase, fades), config speed 1.12. 5 same-text samples to LISTEN to: work/voice_ab/index.html (A old flat michael 1.08, B michael human 1.12, C adam, D af_heart, E bm_george); objective check = pauses 11 -> 12 for michael. Owner picks by ear, then set kokoro_voice in config/growth.yaml. Public-domain human recordings (LibriVox/Openverse) cannot voice new scripts (text must match the recording): only useful as fixed-text clips. edge-tts/other unofficial TTS stay out (official-APIs-only rule); Piper/XTTS not installed (not tested). SOURCES (owner decision relayed): campaign clips use the campaign's own assets/audio; growth account never uses campaign sources.

(Older dated entries moved to CHANGELOG.md; keep this file short.)

(Entries from 2026-12-06 and earlier, incl. old PROVEN/UNPROVEN tables, moved to CHANGELOG.md.)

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

## Agent task queue
Work these in order: docs/tasks/01-graphics-upgrade.md, docs/tasks/02-youtube-api-audit.md.

## Open follow-ups
1. Post clips 2 and 3 (spaced), each: workflow → submit IG/FB → YouTube Studio upload → submit.
2. Act on Jason's TikTok answer; if TikTok is required, shift effort to BOXABL / campaigns without that rule.
3. Decide whether future clips use the motion-graphics split layout (owner liked the direction).
4. Audit before installing: Bang Motion, Vox Director, Huashu Art Motion, Claude Drawing, anidoodle, Lemo-Opuscar,
   Cinematic Skill (from owner's reference reels).
5. Weekly learning loop (views → posted.csv → report) not built yet.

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
