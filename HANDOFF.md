# 2026-12-26 THE LOOP (worker): new `supervisor.py` + `core/` + `studio/` + `config/pipeline.yaml` run campaign list -> owner's pick -> moment, story, headline -> reel -> approval by mail -> draft or post -> views at 3/12/24/72 h -> reason -> one better version. Start: `./start_autopilot.sh` (`--dry-run` tests all of it on copies, `--status` shows what waits). README section "The loop" is the guide. The reel engine is outside this repo (path in `config/pipeline.yaml`, guide `engine/SPEC.md` there). Private data only in `data/` (ignored by git). Posting still goes through `post_next.py` and `cr_helper.py`; `posting` and `production` in `config/autopilot.yaml` stay the owner's switches. Older render paths (`pipeline/`, `scripts/build_*_35.py`) are not used by the loop. Changed older files: `scripts/metrics.py` (reads Instagram's skip rate), `scripts/format_finder.py` (more niches); both act on GitHub only after a push. Not committed yet.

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


## Agent task queue
Work these in order: docs/tasks/01-graphics-upgrade.md, docs/tasks/02-youtube-api-audit.md.

## Open follow-ups
1. Post clips 2 and 3 (spaced), each: workflow → submit IG/FB → YouTube Studio upload → submit.
2. Act on Jason's TikTok answer; if TikTok is required, shift effort to BOXABL / campaigns without that rule.
3. Decide whether future clips use the motion-graphics split layout (owner liked the direction).
4. Audit before installing: Bang Motion, Vox Director, Huashu Art Motion, Claude Drawing, anidoodle, Lemo-Opuscar,
   Cinematic Skill (from owner's reference reels).
5. Weekly learning loop (views → posted.csv → report) not built yet.


## Update 2026-12-18 (Claude coordinator)
- Content Rewards takes a link only within 30 min of posting. cr_helper.py submit now uses the Drafts "Submit link" dialog; "ok" only if the site's own list has the link afterwards (since 2026-12-26; before that every refusal was booked as done, see docs/MISTAKES.md); two tries at once, then `urgent` (mail), links >28 min old are marked `expired`. youtube_backfill.py submits each YT link right after its upload. NOT yet proven on a live clip.
- Campaign clips PAUSED by owner (config/autopilot.yaml: production, posting, cloud_production, youtube_studio_upload = false) while reel quality is improved. Growth reels unaffected.
- Discover read waited too little for cards (17 chars saved for 9 days). Fixed; ranking script restored as scripts/campaign_rank.py (campaign_scout.py is now the YouTube clip scout; do not merge them).
- YouTube helper Chrome profile is logged out: owner runs `.venv/bin/python scripts/youtube_upload.py --login` before youtube_studio_upload goes back on.
- Older history (plans, phases, 2026-11-29..12-04 notes) moved to docs/HANDOFF_HISTORY.md.
- 2026-12-18 campaign pipeline: caption CTA from rules (clip.caption_cta); post_next skips Facebook when platforms_allowed omits it (Perplexity, Parrot); cr_helper submit uses the campaign page "Submit clip" dialog when drafts_need_preapproval is false (Perplexity); sources.py downloads campaign Dropbox files; Parrot has NO source video (owner/campaign must supply one); WayinVideo paused (owner on camera). None proven live yet.
- 2026-12-18 YouTube login restored (helper Chrome profile, YT_REAL_CHROME=1 check = LOGGED_IN). Submit dialogs verified read-only (Drafts 'Submit link' + campaign 'Submit clip'), nothing submitted. YouTube audience (28 d): India 37.3%, US 19.6%, Canada 3.0% -> below Perplexity's 40% US rule; Instagram audience still unchecked.
- 2026-12-18 scripts/yt_audience.py: daily read-only YouTube Studio top-geographies -> state/audience.json (Mac helper step yt_audience, weekly_review shows US share). Instagram share still manual.

## Update 2026-12-26
- The loop (README, "The loop") takes over campaign clips: pick, reel, approval, brand draft, post, link, views, second version. It runs on this Mac (`supervisor.py`). The owner switches it on once with `./start_autopilot.sh --setup` (asks for the mail login, posting and YouTube, tests the mail, then starts), then macOS keeps it running (LaunchAgent `com.scalemindsetdaily.autopilot`). Switched on by the owner on 2026-12-27 at 17:10, posting and YouTube on. Approved reels for pages without an API wait for Antigravity in `data/to_post.md` (`hand_pages` in `config/pipeline.yaml`); after a day without a post they go to the owner by mail. Any AI takes over with `~/tools/relay/takeover.py` (AGENTS.md, Start here). The whole dry run, started by macOS the same way, passed on 2026-12-27 at 16:53.
- The way from "yes" to the campaign site: brand draft first where the campaign wants it (all pages of that campaign, YouTube included), then Instagram and Facebook through the API, the link right after it, then the YouTube copy with its own link. On pages without an API the owner gets the file by mail and answers with the link.
- `posting` in config/autopilot.yaml now holds for every machine: posts, drafts and links. Growth reels keep their own switch.
- Alerts that only the Mac can see (`loop-no-mail`, `loop-off` in scripts/health.py) carry `seen-by: mac` in the GitHub issue. Only the Mac closes them.
- The server and the GitHub workflows run these scripts only after they are committed and pushed. Until then the server uses the old ones; those were checked to ignore the loop's entries.
- Proven with stand-ins (`tests/`), on the real site only up to the last button: account rows ticked, link window filled. Not yet done for real: a draft with a video, "Submit clip" with a new post, a YouTube upload by the new code.
- Views so far: `data/cr_posts.json` (72 posts, none accepted yet). 31 Shorts brought 69 % of the views (middle 37, best 657); 40 Instagram reels the rest (middle 1, 19 with none at all).
