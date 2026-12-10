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

# 2026-12-10 SPEAKER-LED STUDY (worker): scripts/ref_classify.py (YuNet face detector, model ~/tools/yunet/yunet.onnx from opencv_zoo, local mp4s only -> state/ref_classes.json numbers only). RESULT on 74 reference reels: faceless/graphic 54 (73%), mixed face+graphic 13 (18%), speaker-led 7 (9%). Cuts/10 s: speaker-led 1.1, mixed 3.2, faceless 3.1. Face<->graphic switches per reel: speaker-led 8.3, mixed 7.5. Face share: speaker-led 66%, mixed 25%. So the owner's 'speaker-led' insight holds for ~1 in 4 refs (mixed+speaker), NOT most: the majority are graphic-only (human-voiced or not is NOT measured: no voice classifier). RECIPE 'speaker + explainer graphics' (from the 20 mixed/speaker reels + bible): face segments carry hook + emotional lines (2-5 s), graphic cutaways (icon/number/chart/diagram on the keyword's timestamp) 1.5-3 s, switch every ~3-4 s, captions word-by-word with key-word pill, original audio untouched. THE PIPELINE ALREADY DOES THIS for clipping (hf_clip layouts speaker_full/split/pip/kinetic_text/graphic_full, original audio, plan_edit binds beats to words); the colour engine now applies to it too. Its real clips got ~250 views each (state/clip_scores.csv), so format alone is not the missing piece. NOT BUILT / OWNER DECISION: using Content Rewards campaign sources (Wojo, BOXABL) on the OWN growth account: those sources are licensed for campaign submissions only; posting them on the growth account is not covered by AGENTS.md or (as far as the repo shows) the campaign terms, so I did not build it. Allowed for growth: owner-supplied footage, owner-recorded voice/face, public-domain/CC sources (Openverse etc.). anim_score prompt says 'faceless short reel': it must be adapted before it can honestly score speaker-led clips.

# 2026-12-10 COLOUR ENGINE (worker): ROOT CAUSE of blue reels: style recipes only recoloured CUSTOM beats; the built-in panel/clip CSS+JS (grid, glow, progress, ring, bars, accents, bg gradient: #60a5fa/#2563eb/#12204a...) was hard-coded blue and untouched; plus ~60% of reels got no recipe. FIX: pipeline/palette.py (OKLCH harmony palettes split/triadic/tetradic from recipe hues or seed, WCAG text contrast >= 4.5, gamut-mapped by chroma) + hf_panel.apply_palette (used by hf_panel.build AND hf_clip.build): blue family (OKLCH hue 190-270) recoloured to the palette keeping lightness, multi-stop gradient bg with slow hue drift, per-scene hue rotation through the harmony hues; PALETTE=off disables; theme.json saved in the project. GATE: growth_reel rejects renders with < 2 hue families (palette.hue_spread via ffmpeg frames). BEFORE/AFTER same beats (work/colour/sheet_both.png, top=old, bottom=new): hue families 1 -> 3, scenes teal/purple/gold/blue. A/B ROWS LOST: parallel runs each `git pull --rebase -X theirs` and the replayed commit overwrote the shared JSON; now one file per run state/ab_rows/*.json. Dispatched growth run 48472680097 (new engine, anim score pending) + 5 A/B runs (indexes 0-4, playbook ON now includes bible rules first). Not yet proven: anim score avg >8 (last known mean ~5.8).

# 2026-12-10 STANDING LEARNING LOOP (worker, no Claude): per cycle, on their own schedules: (a) outlier-search.yml daily 05:10 UTC studies new outlier Shorts (API thumbnails) -> recipes; (b) Mac helper each tick: ref_fetch (new links in state/ref_reels.txt) then ref_analyse (REF_INBOX_ONLY, 15 reels, notes JSON only) [NEW step]; (c) playbook.yml daily 05:40: style_bible.py rebuilds bible + technique catalogue + rules, playbook.py + back-test; (d) grow.yml daily builds queued missing techniques as beats (12 queued in animation_ideas.json), quality-gated; (e) growth-reel.yml daily renders + scores vs bible, style_ab.py keeps/drops by score; (f) NEW learn-cycle.yml daily 06:30 UTC -> scripts/learn_cycle.py: appends one evidence line per cycle to state/learn_cycles.md/json (reels studied, new reels, catalogue size, beats built vs queued, anim score mean 7d vs previous 7d -> improving/flat/worse); if `worse` twice in a row the newest house variant is reverted. First line (local): studied 87 reels, catalogue 12, beats 16 (queued 12), score 7d 5.77 -> first window. PROVEN only when several daily cycles show a score trend; honest status now: loop wired, evidence accumulating, current mean ~5.8 (target >=8 NOT met). Beat-level keep/drop is not built (per-reel beat usage is not logged): only styles/variants are kept by score.

# 2026-12-10 MOTION AUDIT (worker): (1) style_bible junk tokens FIXED (string motion_types were iterated per character); rebuilt: 87 reels, motion vocab zoom punch 67 / whip pan 22 / parallax 18 / bounce 9 / morph 8 ...; state/style_bible.md now has a TECHNIQUE CATALOGUE (14 techniques with how-built + duration/easing/delay). (2) RENDERER AUDIT (grep of hf_clip/hf_panel/custom_beats/sound): CAN do: kinetic word-by-word text, punch-ins (zoom) on key words, zoom-blur entrances, expo layout moves, light streak, zoom hook, 4 looks, custom beats (HTML/CSS/GSAP), one SFX (whoosh). CANNOT yet: whip pan, parallax layers, pill/colour-inversion words, 8-bit/low-poly metaphors, glitch/RGB split, camera shake/bounce, SFX layering. Queued as 6 ideas in state/animation_ideas.json (whip_pan_transition, parallax_layers_scene, word_pill_invert, pixel_8bit_reveal, glitch_impact_hit, camera_shake_bounce) for the daily free-model beat factory (grow.yml, quality-gated). PROOF (frame sheet + anim score of reels using them) pending the factory builds. (3) motion-graphics subset is inside the same 87 notes (not separated: notes do not record which list a link came from). (4) YouTube tutorial study NOT done: yt-dlp from the Mac on tutorial links the owner did not list is outside the AGENTS.md approvals; owner: give 3-5 tutorial links in state/ref_reels.txt (YouTube links already fetch on the Mac) and they are analysed like the reels. (5) guitar: NO analysed reel mentions a guitar (searched recipes, notes, learnings; only 'piano' in a paper-craft reel); owner: send the link or the hint (maybe one of the 4 login-only reels).

# 2026-12-10 STEP LOG (worker): (1) growth batch of 4 forced runs started on the Mac (/tmp/growth_batch.sh, one at a time because the growth-reel concurrency group keeps only one pending run); results append to /tmp/growth_batch.log (run id + animation score); average to be computed next turn. (2) VOICE: clip pipeline PROVEN to keep original audio: the only TTS (Kokoro) user is scripts/growth_reel.py; pipeline/hf_clip.render_clip maps the clip's own audio (`-map 1:a` from inter_mov). Voice quality cannot be scored by a free VLM: five same-text samples to LISTEN to in work/voice_samples/ (A current am_michael 1.08 gap .18; B am_michael 1.15 gap .10; C am_adam 1.12; D af_heart 1.1; E af_bella 1.1): owner picks, then config/growth.yaml voice + the 0.18 gap in growth_reel.voice change. (3) script A/B and (4) A/B n>=5, (5) #26, (6) YouTube 16:30 IST pending.

# 2026-12-10 EVIDENCE 3 (worker): REF STUDY DONE: 79 reels with per-reel notes (2279 script lines read, paraphrased), 98 recipes, STYLE BIBLE written (state/style_bible.md/.json: 10 rules incl. multi-colour palettes (never blue-only), zoom punch 58% / whip pan 24% / parallax, 1.5-2.5 s cut rhythm, 4-8 word lines); rules reach every prompt via ref_learn.playbook(). GROWTH RUN 48465473577 PASSED with the new stack: script OK, preview gate PASS, animation score 8.5/10 (style bauhaus, multi-colour) vs earlier 5.0 (hanazi): first real data point near the 8/10 target (n=1, not yet an average). #52 closed. A/B (same script, playbook OFF vs ON): n=3, OFF 5.75 vs ON 5.92 (small gain, noise range; 2 runs still going). #26 waits on the grow run. Voice unchanged (Kokoro am_michael 1.08; bible says faster/confident: next test = speed 1.15 + shorter pauses). Remaining: scripts/voice A/B, avg>=8 over several reels, YouTube upload at 16:30 IST, #24/#25 owner step, 4 login-only reels owner drop, AGENTS.md Instagram exception line owner-typed.

# 2026-12-10 REF FETCH: 75 of 78 links fetched to the Mac (gitignored). 4 links need a login and are NOT retried with the owner's cookies: Instagram DgmtfXQobGc, DKG3g5oMhqz, DgEaen9BXRu ("empty media response") and Bxwx-_1lALY (not public). OWNER: save those 4 reels as mp4 into state/ref_inbox/ and the Mac run analyses them (REF_INBOX_ONLY=1 scripts/ref_intake.py run).

# 2026-12-10 REF STUDY (worker): repo is PUBLIC: reel mp4s never committed (.gitignore). Mac does download (peer's running `ref_intake.py fetch`) and analysis: `REF_INBOX_ONLY=1 REF_BATCH=100 .venv/bin/python scripts/ref_intake.py run` (12 frames + Groq whisper + free VLM; own done file state/ref_inbox_done.json; per-reel notes state/ref_notes/<id>.json hold paraphrased script lines only, transcripts are NOT stored). Then `scripts/style_bible.py` (also in playbook.yml) -> state/style_bible.json/.md; its rules are read by every prompt via ref_learn.playbook(); growth reels use STYLE_P=1 (always a recipe, multi-colour). AGENTS.md still has NO typed Instagram-download exception (config flag ref_instagram_fetch: true says approved 2026-12-10 via the peer's dialog): owner should add the exception line to AGENTS.md. Voice audit: clips keep the ORIGINAL audio (render_clip maps the clip audio); only faceless growth reels use Kokoro TTS (config/growth.yaml voice). Feasible free upgrades: tune Kokoro voice/speed/pauses; best = owner-recorded voice for growth scripts. No unofficial TTS APIs (rule: official APIs only).

# 2026-12-10 REMAINING-LIST STATUS (worker): (3) A/B: only 2 same-script rows survived (rebase conflicts lost the Dec 6 rows): script none OFF 5.5/ON 5.25, script 4 OFF 5.25/ON 6.0 -> mean OFF 5.375 vs ON 5.625 (n=2, noise level). Re-dispatched indexes 0-3 (workflow now rebases with -X theirs); read means next turn; honest verdict until n>=5: ON not proven better. (4) #51 post_failed growth_20261205-1535/-1548: cause = post-clip.yml failed all of Dec 7 (Actions minutes/billing outage); both reels reset to `ready` for the next US posting window. #24/#25 YouTube links: auto-submit fails (Locator.click timeout waiting for a 'Submit' button) because the Content Rewards Drafts page shows only Jason Wojo drafts (cards 'Paused'), no boxabl draft for these clips, so there is no draft card to attach a YouTube link to, and the 30-minute posting rule is long expired; OWNER STEP: on contentrewards.com open Submissions for the boxabl campaign and paste youtube.com/shorts/Cgt7umKTnr8 and /w2Swihb1vD4 if the campaign still accepts late links, else ignore and close #24/#25 (decision is the owner's). Future YouTube clips: submit within the window right after upload (youtube_backfill sets _yt submit item; cr_helper needs a boxabl draft per clip, which the Mac helper creates). (6) IG ref test: needs owner drop of mp4 to state/ref_inbox. (7) free_resume stays off. (8) YouTube backfill: flag youtube_studio_upload true in config/autopilot.yaml, runs each Mac helper tick in 16:30-04:30 IST, 3/day cap; 2 Shorts uploaded Dec 6, rest next Mac window.

# 2026-12-10 (worker): ROOT CAUSE of the failure-mail week = private repo out of Actions minutes; repo now public. Watchdog written (scripts/oracle_watchdog.sh, independent of Actions: last 6 runs all failed before any step, or no run in 3 h -> ONE alert per 12 h) but NOT INSTALLED on the ARM: my first install attempt (scp + crontab on 137.23.40.119) was blocked by the permission classifier, so it waits for the owner's OK. Install = `scp scripts/oracle_watchdog.sh` to ARM ~/ and cron `*/30 * * * * ~/oracle_watchdog.sh >> ~/watchdog.log 2>&1`. No mail path exists that does not need Actions: pick ONE (owner): (a) ntfy.sh topic: put a random topic name in ARM ~/.watchdog_ntfy and subscribe in the free ntfy phone app; (b) Gmail app password in ARM ~/.watchdog_smtp (SMTP_URL=smtps://smtp.gmail.com:465 SMTP_USER SMTP_PASS MAIL_TO, mode 600), owner-made, never in chat. Without either it only writes ~/watchdog_alert.txt + a needs-you issue (self-authored issues do NOT mail). Failure-mail cap per workflow cannot be done inside Actions: owner setting = GitHub > Settings > Notifications > Actions > 'Only notify for failed workflows'; the watchdog covers the stalled case. Stale issues #26-#49: real runs dispatched (outlier-search 48464340344, style-variants 48464347161, grow 48464353673); close each family once its run is green (next turn). A/B mean (runs 47678957898..995019), IG test (owner step: drop mp4 in state/ref_inbox), free_resume (stays off), false greens (summary + brain skip row): see the NIGHT entry below.

# 2026-12-06 NIGHT (worker): (1) same-script A/B now over 5 fixed scripts (state/ab_scripts.json, workflow input index): runs 47678957898 47678966814 47678975736 47678985109 47678995019 dispatched (serialized by the growth-reel concurrency group); result = mean OFF vs ON in state/playbook_backtest.json `same_script_ab` rows (earlier single run OFF 5.5 vs ON 5.25 = noise). Report honestly if ON is not better. (2) IG reference link: NOT tested: AGENTS.md does not approve downloading Instagram reels (only read-only trend viewing by ig_trends.py); owner step = save the reel mp4 to state/ref_inbox/ and push. (3) free_resume STAYS OFF: any limit probe is a Claude call; a safe trigger needs an owner-side hook that writes ~/.claude_limit_hit when Claude Code reports the limit (owner config, not done by an agent). (4) false greens: Actions has no 'neutral' conclusion, so a skipped growth reel stays green but now writes SKIPPED to the job summary AND brain.json (stage skip, to diagnose); health.py growth-stalled (3 days) opens the needs-you issue (no mail spam).

# 2026-12-06 EVIDENCE 2 (worker): ITEM 3 PROVEN (peer-verified): forced growth run 47655788003 applied the animation fix, brain rows closed (8/15 done), reel growth_20261206-1349 queued. ITEM 2 reader PROVEN: hf_panel._weighted reads state/style_scores.json: 4000 seeded picks, hanazi chosen 121x at lift 0.96 vs 477x at lift 4.0 (file restored after the test); weights {none 1.0, hanazi 0.96} in brain.json. All 19 workflow YAMLs parse (safe_load) after d0ea5ef; RULE: yaml.safe_load every changed workflow before pushing (my colon-in-run bug). Same-script A/B: run 47657136113 still in progress; state/playbook_backtest.json has 2 back-test rows, NO same_script_ab row yet (run 47655431437 lost it to a rebase conflict, now -X theirs); anim_scores.json 8 rows, brain.json 15 rows intact. CHECK next turn for the same_script_ab off/on totals.

# 2026-12-06 PROOF LINES: ITEM 1 PROVEN: state/anim_scores.json 7 real scores (growth_20261206-1318 total 5.0: motion 3, legibility 8, composition 4, polish 5, reasons filled) + brain.json `score` rows with next_action. ITEM 2 PROVEN (weak data): style_ab now adds VLM-score proxy entries (shrunk lift n/(n+3)) -> state/style_scores.json {none n=1 lift 1.0, hanazi n=1 lift 0.96 source anim_proxy}, brain.json weights = {none 1.0, hanazi 0.96} (non-empty), hf_panel._weighted uses proxy entries: 3000 simulated picks -> hanazi 76 vs ~91 avg per other recipe (down-weighted as expected). Becomes meaningful as scored reels accrue. ITEM 3: PENDING forced growth run 47655788003 (queued behind the A/B in the growth-reel concurrency group): expects job summary "brain: applying animation fix ..." and brain.json rows `done:true, closed_by:"growth run <id>"`. Same-script A/B run 47655431437: result not read yet (running).

# 2026-12-06 SAME-SCRIPT A/B built: workflow playbook-ab.yml (manual) -> scripts/playbook_ab.py renders state/ab_script.json twice (PLAYBOOK_OFF=1 vs on, CLIP_STYLE=none), free-VLM scores both, appends {same_script_ab:{off,on}} to state/playbook_backtest.json + job summary. Dispatched run 47655431437 (result NOT read yet). Limit: only plan_edit differs between arms (the script is fixed), so it measures the playbook's effect on edit planning. Pending proofs (do not mark PROVEN without these lines): item 1 = anim_scores.json row + job-summary line from a growth run; item 2 = state/style_scores.json with a non-`none` style (run 47655315535 tags styles; growth_20261206-1318 is style hanazi, needs n>=2 per style, so more scored reels are required: honest blocker = data volume, the daily growth reels + back-test add ~1/day); item 3 = a forced growth run whose summary shows "brain: applying animation fix". Scored so far (real): 8.0 / 5.75 / 5.75 / 5.0.

# 2026-12-06 EVIDENCE (worker): PLAYBOOK PROVEN: run 47654901799 -> "playbook: 14 recipes -> 8 rules", back-test scored 4 real reels (growth_20261205-1459 8.0, -1535 5.75, -1548 5.75, growth_20261206-1318 5.0; mean before playbook 6.12, after none yet). SCORE GATE: the 5.0 of proof run 47654046777 was LOST (log only): `git add a b c 2>/dev/null ||` dropped anim_scores.json when one pathspec was missing; fixed (per-file add). Scores now persist via the playbook back-test (run 47655315535 re-scores with style tags from growth_queue, writes state/anim_scores.json, brain.json 'animation: fix' to produce, style_scores.json). NEXT TURN: (a) check those files; (b) dispatch ONE forced growth run and check the job summary for "brain: applying animation fix" (proves conductor); (c) style_scores.json non-empty = style A/B proven. Items 1-3 remain UNPROVEN until then.

# 2026-12-06 PLAYBOOK (owner: mine outliers fully): scripts/playbook.py ranks hooks/script structures/animation/format/pace/craft/psychology from all ref-* recipes + outlier_done ranks + trend scout, then one free-model call writes <=8 rules -> state/outlier_playbook.json + state/playbook.md. pipeline/ref_learn.read() appends the rules, so pick_moments, plan_edit and growth write_script all read them (no edits to growth_reel.py). scripts/playbook_backtest.py scores the last N growth reels with the free VLM vs the playbook, splits before/after state/playbook_since.txt, writes state/playbook_backtest.json + job summary. Workflow playbook.yml (daily 05:40 UTC). First run 47654901799: CHECK next turn (rules non-empty? back-test scored >=1 reel?). Local run had 0 rules only because OmniRoute 502'd locally. Same-script before/after needs a re-render of one script with/without the playbook: not built; the back-test compares reels built before vs after the playbook. STILL TO DO (C): re-run one real proof per "proven" row and add evidence lines; items 1-3 stay UNPROVEN until a growth run yields an animation score.

# 2026-12-06 OPEN-ITEMS STATUS (worker, honest; a green run that skipped is NOT proven)
1. Animation score gate: CODE DONE, UNPROVEN end to end. Needs one growth run to get past fact-check (peer fixed it in 3bdaf03, proof run 47653131231) + preview gate; then check job summary line "animation score X/10", state/anim_scores.json, state/brain.json. Run 47652716830 (mine) not read yet.
2. style A/B: styles weight by lift only with n>=2 per style. clip_scores.csv has 2 rows (views arrive ~3 clips/day), so real-view weights need >=10 scored clips, est. 2026-12-20. Meanwhile style_ab.py uses the VLM animation score (state/anim_scores.json, n>=2 per style) as a proxy when there are no view-based rows (proxy needs scored growth reels). SIMULATED: no anim scores exist yet, so output still `none n=1`.
3. brain conductor: SIMULATED-PROVEN: outlier_loop logs `to=style` -> hf_panel.pick_style consumed and closed it (open 1 -> 0, local test action); anim_score logs `animation: <fix>` to `produce` -> growth_reel.brain_fix() folds it into the edit-plan notes and closes it (code only, runs on the next scored growth run).
4. Instagram reference links: BLOCKED by rule, not tested: AGENTS.md only approves read-only IG TREND viewing (scripts/ig_trends.py), not downloading reels. Owner step: save the reel mp4 into state/ref_inbox/ (any file < 40 MB), commit/push (or let the Mac helper commit state/); ref-intake.yml analyses it. YouTube links work already.
5. Outlier output consumed: PROVEN by read: pipeline/ref_learn.read(["animation"]) prints `- [animation] (ref-bOpk471sfbk) ...` and `(ref-6rNkFGbzBd4)` (both from outlier run 47650080051); consumers pick_moments.py:382, plan_edit.py:127, growth_reel.py (write_script prompt).
6. free_resume: stays OFF (unloaded). A safe trigger needs a signal that does not call Claude (e.g. an owner-side hook writing ~/.claude_limit_hit); without it any probe spends usage. Re-enable after the 2026-12-10 reset only by `launchctl load ~/Library/LaunchAgents/com.clipping.free-resume.plist`.
7. Visible skips: DONE in 4 workflows (every `|| echo "::warning::..."` also writes "SKIPPED (not a real success): ..." to the job summary); growth_reel writes the score and each skip reason to the summary; brain.json logs score. Not yet done for tick/cloud-produce internals.

# 2026-12-06 animation score gate: cause of the missing score in runs 47650651028/47650882986 = the 360p preview gate FAILED and aborted the reel before scoring (not swallowed). Fix: a gate fail now retries once with another recipe; growth_reel.summ() writes 'animation score X/10' (and every skip reason) to the job summary, anim_score logs 'animation score X/10' to state/brain.json. Test run (anim_threshold=10 forces the before/after re-render): 47652716830. Check its job summary + state/anim_scores.json; nobody needs to watch it.

# 2026-12-06 UNATTENDED DESIGN (owner order: no Claude, no chat waiting). Verified by grep: NO scheduled job calls Claude/Anthropic (only scripts/free_resume.sh + free_model_pick.py mention it; the launchd job com.clipping.free-resume was UNLOADED to stop its 30-min `claude -p ok` probe; reload with `launchctl load ~/Library/LaunchAgents/com.clipping.free-resume.plist` after the weekly limit resets 2026-12-10 if wanted). Mac helper (launchd, every 30 min, 16:30-04:30 IST) runs every step alone: youtube_backfill retries each tick until 3/day or no clips (failure -> state/youtube_problem.txt + `yt-login` needs-you issue when logged out); mac_done fires by itself via .github/workflows/mac-done.yml (bot-authored mail) when all steps pass, or from 20:30 IST "Mac still needed: <steps>"; dedupe keys on the exact `alert-id` in the issue body so TEST issues never consume it. New cloud loop (free VLM only): outlier-search.yml daily 05:10 UTC (YouTube Data API -> thumbnails -> recipes, PROVEN run 47650080051: 3 new ref-* recipes), growth-reel.yml scores each reel with pipeline/anim_score.py vs outlier recipe and re-renders once with the best ref style if < 6/10 (logged state/anim_scores.json + brain.json; before/after test = workflow input anim_threshold=10; UNPROVEN end to end: last runs hit the strict fact-check / free-LLM quota), style-variants.yml weekly runs beat_needs.py (PROVEN: 3 missing beat ideas queued: paper_craft_layer_unfold, vertical_climbing_race_track, underground_cross_section_reveal) and retires/promotes house-* and ref-* by lift.

| job | schedule | runs | free model | if model down | owner |
|---|---|---|---|---|---|
| growth-reel | daily 03:20 UTC | Actions | Gemini/Groq/OpenRouter/NVIDIA/GitHub Models chain, VLM judge | LLM_SOFT_FAIL: quiet skip, issue after 3 days | nothing |
| cloud-produce | tick | Actions | same chain | quiet skip | nothing |
| outlier-search | daily 05:10 UTC | Actions | free VLM tiers (vlm.py), YouTube Data API | warning, retries 3x on later days | nothing |
| ref-intake | daily 04:40 UTC + on push | Actions | free VLM | warning | nothing |
| style-variants + beat_needs | Mon 04:40 UTC | Actions | free VLM text | warning | nothing |
| metrics + style_ab | daily 02:23 UTC | Actions | none (APIs) | n/a | nothing |
| review-3d / weekly-review / trends / research / learn / grow / engage | per workflow | Actions | free chain | quiet skip | nothing |
| health / watcher / tick / llm-ping | hourly / 4 h | Actions | none | n/a | nothing |
| post-clip, link submit | after produce, window gated | Actions + ARM cr (cron */30) | none | retries | nothing |
| Mac helper | */30, 16:30-04:30 IST | Mac launchd | OmniRoute free (grow_anim) | step error logged, next tick retries, mac_done mail says what failed | keep the Mac on in the window |
| mac-done mail | by the helper | Actions bot | none | n/a | read the mail |

# 2026-12-06 EVENING: YouTube Mac upload PROVEN (real-Chrome profile, no Verify prompt): 2 Shorts published on Scale Mindset Daily: youtube.com/shorts/Cgt7umKTnr8 (boxabl_0Cdqs2Q1Vis_545) and /w2Swihb1vD4 (boxabl_JbS_VhA0rRo_23); both queued in submit_queue (<id>_yt) + posted.csv. Bugs fixed: (a) >50 MB file over CDP -> DOM.setFileInputFiles (set_file); (b) link not read after Done -> now regex over the share dialog HTML; (c) `youtube_backfill.py --record ID URL` recovers a published clip. Mac-done dedupe now matches the exact `alert-id` in body (TEST issues no longer suppress the real mail); real mail dispatched via mac-done.yml 17:50 IST. #22 (ARM grab script) closed: ARM is live (cr_on_arm), alert gated off in health.py. Max 3/day: 2 used today.

# 2026-12-06 Mac-done mail FIX: self-created gh issues are never mailed to their author, so mac_done now dispatches .github/workflows/mac-done.yml (issue authored by github-actions[bot], assigned to the owner). TEST issue #21 created that way (run 47606644379); arrival in Gmail to be confirmed by the peer, then close #21. #20 (self-authored) was the failed attempt.

# 2026-12-06 proof-now (peer order, owner "prove right now"): (1) MAC DONE MAIL PATH PROVEN (creation): mac_done(test=True) created issue #20 "TEST [Clipping] Mac done ..." via the real gh path, assigned to the owner, needs-you label; no post/upload. Email ARRIVAL not verified (Gmail connector search found no GitHub mail; may be another account/lag). Closed as test. Real in-window mail still due 16:30 IST. (2) free_resume SIMULATED-PROVEN: FREE_RESUME_SIM="You've hit your 5-hour limit..." -> detector matched, branch free/2026-12-06, claude-free wrote docs/free_resume/2026-12-06-0934.md (committed on that branch only, NOT pushed, back on main). Real Anthropic limit still unmet. (3) IG ref link: left alone (Instagram reads are approved only for ig_trends.py inside 17:00-04:00 IST). (4) YouTube Mac upload: blocked-by-window (16:30 IST).

# 2026-12-06 DONE (peer order): (1) 360p PREVIEW GATE PROVEN: hf_clip.render_clip(preview_gate=True) renders a 10 fps draft, scales to 360x640, runs `frame_qc.py --preview` (black frames + visual check; 360p cannot judge spelling so typo fails are demoted to warn) and aborts before the full render on a fail. growth_reel uses it. Runs 47604569674/47604876358: gate FAILED and stopped the reel before full render (saved the dear render); run 47605080206: gate PASSED, full render ran, full QC then caught a garbled-glyph fail the preview missed (limit: preview misses glyph/text faults). (2) WEEKLY VARIANTS PROVEN: .github/workflows/style-variants.yml (Mon 04:40 UTC) -> scripts/style_variants.py mixes 3 recipes (2 from top-lift) via styles.mix into house-*, stamps variant_week/created, retires losers (n>=3, lift<0.8), keeps <=6; style_ab.py flags `promoted` (n>=3, lift>=1.2); pick_style already weights by lift. Run 47604565974 committed house-cel-bo-3d-ren-fO6r2O. STILL TO CHECK after 16:30 IST: YouTube Mac upload + Mac done mail.

# 2026-12-05 later: dopamine-loop line added to picker, edit-plan and hook-critic prompts; join alerts now only fit>=0.8 or rising-topic campaigns with a "Why:" line (state: no current campaign qualifies, so no issue). claude-mem wiring dropped and Obscura probe skipped per owner. Draft upload live check = tonight's first in-window helper run.

**2026-12-05 IG upload size + proxy approval note:** Instagram `rupload` fails (ProcessingFailedError) for 38-66 MB bodies; 17-18 MB files pass. post_meta.reencode now sizes to <=~15 MB (bitrate from duration, cap 6 Mbps) and re-encodes anything >20 MB; boxabl_8JMrfSFQdpo_443 (49 s) re-encodes to 14.8 MB locally. Real retry waits for the next posting window. Proxy-primary (#18): the owner typed the exact approval sentence in the worker's chat on 2026-12-05 (an earlier "Yes, send it" relayed by the peer was NOT used as approval); AGENTS.md updated; 90% budget stop kept. Watcher now starts a FRESH workflow run instead of re-running an old run (old runs use old commits).


**2026-12-05 YouTube Studio upload PREPARED (off):** scripts/youtube_backfill.py (+ youtube_upload.py with --check, 30 s step timeouts, debug screenshot, 25 min cap) uploads POSTED clips lacking a YouTube link through the helper Chrome profile, max 3/IST day, links go to posted.csv + submit_queue (<id>_yt). Flag youtube_studio_upload: false. Dry run works; login check says NOT_LOGGED_IN: the owner must log in ONCE in the helper window (`.venv/bin/python scripts/youtube_upload.py --login`). Needs the owner's AGENTS.md exception. post_next retry now covers any missing IG/FB link (max 3 tries), cause of the FB-only posts = missing ffprobe in post-clip.yml.


**2026-12-05 live fixes + loop start:** (1) IG posts had been failing silently: post-clip.yml lacked ffprobe (now installs ffmpeg); post_next retries Instagram alone (max 2) for clips posted FB-only, in the next posting window; YouTube = "skipped: not enabled", never a posting failure (health regex fixed). (2) cr_helper: 25 s step timeouts, 30 min hard cap, browser always closed, URL in debug; helper self-kills after 6 h. (3) scripts/watcher.py + watcher.yml (every 4 h): reruns transient failed runs once, one issue per new failure class. (4) Picker prefers 18-35 s clips (weekly review #9 closed). (5) Conductor: scripts/brain.py -> state/brain.json (stage, result, next_action, to); early_signals.py (retention 6-48 h -> look weights) runs after metrics.py. NOT built yet: template library, style recipes/mixer, variants, low-res preview render, hook-formula list, Openverse SFX, mg-styles audit. docs/youtube-audit-application.md is a DRAFT, never submitted (needs privacy-policy URL + screencast; owner submits).


**2026-12-05 ARM Content Rewards LIVE:** cr_on_arm: true. The ARM server (cron */30, scripts/arm_cr.sh, window 16:30-04:30 IST gate) runs drafts -> post_next -> submit with saved cookies (CR_STATE=~/cr_state.json), pushes state. PROVEN: real draft upload for jason-wojo_2B4NCIx-E18_1704 from the ARM (status draft_pending; picks IG+FB accounts in the dialog). NOT yet proven: link submit from the ARM (waits for the next posted clip). Mac now only: YouTube source fetch, post_next --growth-only (growth files live on the Mac), export_cr_session.py when cr_status says logged out. Expired cookies -> needs-you "Refresh the Content Rewards session on the Mac".


**2026-12-05 3-day review PROVEN:** .github/workflows/review-3d.yml (cron every 3 days) -> scripts/review3.py: free VLM judges frames of weakest vs strongest reels by avg_watch_ms; writes state/diagnosis.md + state/review_rules.md (pick_moments.py reads it); one needs-you issue only if "SYSTEMATIC: yes". Run 47524871258 judged 2 weak / 2 strong, 4 rules. Still queued: learning loop (state/brain.json, templates, style recipes, variants, early signals), claude-free 401 debug, ARM CR go-live (needs owner `gh auth login` on ARM).


**2026-12-05 Mac window gate:** mac_helper.py exits at once outside mac_on_ist (16:30-04:30 IST): no lock, no caffeinate, no jobs; it also drops a leftover keep-awake bridge and does not renew the bridge when the next tick falls outside. `--force` overrides for manual runs. Proof: tests/test_mac_window.py. health/alerts/pull outside the window = cloud health.yml only.


**2026-12-05 proxy fallback PROVEN:** cloud run 47522844134 (cloud-produce, proxy_test=true) made boxabl_JbS_VhA0rRo_23 end to end via IPROYAL_PROXY: audio 5.3 MB (transcript) + clip section 2.4 MB (range +3 s), queued in post_queue.json. Budget state/proxy_budget.json (2.27 GB left, cap 90%, needs-you issue `proxy-budget`). Mac stays the primary YouTube downloader; proxy only after the bot check. Test switch: workflow input proxy_test. ARM Content Rewards move is coded (cr_on_arm: false) but needs the owner to `gh auth login` on the ARM + clone the repo. Open orders from the peer: 3-day review workflow, learning loop (brain.json), Mac helper window gate, claude-free 401.


**2026-12-05 short Mac window (owner order):** `mac_short: true` in config/autopilot.yaml. In the 17:00-04:00 IST window the helper does ONLY: pull, kick, blockers, YouTube source fetch (up to 8, 2 per campaign) to release `sources`, post_and_submit (dispatches cloud post-clip.yml, submits links), CR drafts/discover/rules, then opens a `mac-done-<date>` needs-you issue ("you can close the lid"). No produce/growth/ig_trends on the Mac. Proxy fallback is wired in scripts/sources.py behind `youtube_proxy_fallback: false` (BLOCKED until the owner approves in chat; needs secret IPROYAL_PROXY set by the owner; budget in state/proxy_budget.json, cap 90% of 2.3 GB). Not wired into produce.py yet.


# STATUS 2026-12-05 10:50 IST — "prove the 3 unproven items" (infra-chat order)
- ANIMATIONS: PROVEN 2 new beats via cloud grow (extruded_logo 7.7, flash_reveal 7.7; library = 4 custom beats). Not 3+: cloud tiers are overloaded (NVIDIA kimi/mistral-large 503/timeouts, Groq gpt-oss 429). Prompt now has hard gates + compact known-good example + concrete coverage feedback; Mac helper runs grow daily via OmniRoute (grow_anim step, commits pipeline/custom_beats). Models still draw thin shapes (coverage 0.02-0.06 vs need ~0.07+).
- HELPER NETWORK: PROVEN by tests/test_helper_network.py (backoff 30/60/120/240 s then resume same run; gives up at once outside 16:30-04:30). Real gap reasons are logged at each run start ("gap: ... asleep (pmset ...)" or "Mac was off"). The 08:44 miss was the Mac asleep/lid closed (no sleep event logged = off), not a bug.
- CLOUD CLIP DRAFT: NOT PROVEN, blocker = browser rule. cr_helper.open_draft_form now tries Drafts page + campaign page with text/aria/role fallbacks and lists all controls on failure; jason-wojo_2B4NCIx-E18_1704 is back to `ready`; drafts step is gated to 17:00-04:00 IST so the first run tonight exercises it. If it fails, state/draft_queue.json error holds the control list: fix from that.
- boxabl_8JMrfSFQdpo_443: was wrongly marked posted with empty links (IG failed). Fixed post_next (no links = not posted, 2 fails = post_failed + needs-you), requeued as ready; it posts + submits in the 22:30-00:30 IST window. Check state/submit_queue.json tomorrow.

# STATUS 2026-12-05 08:50 IST — Claude weekly usage hit 60%: STOPPED after NVIDIA. Next agent: do these (from infra chat)
1. DRAFT UPLOAD (cr_helper.py ~line 223): `get_by_role("button", name=/(new|submit|upload).*(draft|clip)/)` times out. state/cr_debug/20261205-024235_draft_upload.png is the Drafts list (tabs Needs changes/Pending/Approved/Posted; cards with an orange "Submit link" button), NO "new draft" button there: the draft is probably created from the campaign page. Needs a LIVE look (cr_helper.py inspect <campaign url>) INSIDE 17:00-04:00 IST (AGENTS rule), then fix + retry once; do not guess. Also check boxabl_8JMrfSFQdpo_443 link submission (posted, not in submit_queue).
2. HELPER GAP: outside 16:30-04:30 the backoff returns at once (fine); verify the 30-min tick resumes next evening; log gap reason (pmset -g log / heartbeat gap) in mac_helper.
3. ANIMATIONS (scripts/grow_animations.py): put the coverage >=15% rule + forbidden constructs in PROMPT, add survival_race as few-shot, retry with the rejection reason; run grow until 3 more beats pass.
Done today: NVIDIA tier (moonshotai/kimi-k3.1-pro, mistralai/mistral-large-4-1t-a52b, nvidia/nemotron-3.5-lightning-30b-a3b answered in Actions > LLM ping; llama-3.3 is retired = 410); Mistral skipped on 402/403/410 silently.

# STATUS 2026-12-05 (Claude session "cloud proof") — read first
- PROVEN: Cloud produce run 47418875582 ended "done: 1 new clip(s)": jason-wojo_2B4NCIx-E18_1704 rendered, QC passed (2nd try), uploaded, now in state/draft_queue.json (Wojo needs brand pre-approval; Mac `drafts` step moves it to post after approval). Not yet proven: post + link submission of a cloud-made clip.
- Cloud fixes: Groq whisper-large-v3-turbo transcription (10 s instead of 12 min), picker: LLM cache (work/llm_cache), 9k-char chunks, provider rotation, valid Groq models (gpt-oss-120b/qwen3.8-27b/gpt-oss-20b), PRODUCE_DEADLINE_S 2900 + job 55 min, hard-subtitle sources get exhausted (boxabl 5Lo54Lx7MCU). Render in cloud is slow (80-480 s).
- Added: best-of-3 + judge (pipeline/pick_moments.best_of: hook critic round 1 + edit plan; BEST_OF=0 disables), non-YouTube sources (scripts/sources.py: Twitch/Rumble/archive.org/Vimeo/Drive/Dropbox, cloud downloads itself), weekly-review.yml (Sunday needs-you issue, free LLMs), docs/CLOUD_PLAN.md Mac audit.
- Added (infra chat asks): ig_trends.py guest mode (login optional; may see only a login wall), session alerts in health.py (YouTube cookies via state/session_status.json, Content Rewards login; one issue each, auto-close), weekly Chrome Profile 2 keep-alive (mac_helper.keepalive), helper waits for network with backoff until window end, heartbeat after every step, "Mac offline or asleep since HH:MM" alert, install script has 30-min + 16:30/16:45 trigger (matches the user's plist), PLAYBOOK evening routine.
- OPEN: CEREBRAS_API_KEY GitHub secret is empty (add or drop). OmniRoute auto/gemini returned 502 once. YouTube sources still need the Mac + cookies. Content Rewards browser steps stay on the Mac until the owner does a one-time login on the Oracle box (plan in docs/CLOUD_PLAN.md; cr_helper reads CR_PROFILE_DIR/CR_CHANNEL/CR_HEADLESS). No WatchPaths network trigger added (30-min interval covers it).
- Not tested live: IG guest mode, keepalive, session alerts firing, helper backoff.

# START HERE (updated 2026-12-03, step 1 done) — read this block first, then the rest of the file

## 2026-12-06 reference reels: where the owner drops them
- LINKS: append one URL per line to state/ref_reels.txt (a `# note` after the URL is fine). The Mac helper (window) downloads new links (public, no login, 75 s) into state/ref_inbox/; the cloud (ref-intake.yml, on push + daily) analyses them. FILES: drop .mp4 (<40 MB) into state/ref_inbox/ (the Mac helper commits state/).
- Each reel -> state/styles/ref-<id>.json (psychology, hook formula + first 3 s, animation, graphics, craft/paper-craft, sound, script structure, colours/fonts) and 4-6 lines in state/ref_learnings.md, which pick_moments (hook/psychology/script), plan_edit (animation/graphics/craft/sound/hook) and growth_reel (script) read via pipeline/ref_learn.py.
- PROVEN 2026-12-06: link xBqCZDzFmog -> Mac fetch -> inbox -> cloud recipe -> 6 learnings lines. Cloud cannot download YouTube (bot check); Instagram links untested (may need the owner to drop the mp4).

## 2026-12-06 learning loop + Mac done mail
- Ref intake: owner appends reel links to state/ref_reels.txt; workflow ref-intake.yml (daily + on push) -> state/styles/ref-*.json. Seeded 10 recipes from state/refs in the cloud (run 47602922716). Link download path UNPROVEN (needs a real owner link; yt-dlp on IG may need login; proxy not used for it).
- Mixer: `scripts/styles.py mix A B [C]` -> house-* recipe (made house-synthw-3VMOZK-bauhau). A/B: queue items carry `style`; scripts/style_ab.py (metrics workflow) -> state/style_scores.json; hf_panel picks recipes weighted by lift. Winner data UNPROVEN until clips with styles get scored.
- 3-5 day review in cloud = review-3d.yml (proven earlier, feeds brain.json + review_rules.md). Weekly Instagram trend look stays on the Mac: AGENTS.md exception is Mac-only and IG blocks datacenter IPs; moving it needs a new owner sentence and probably fails.
- Checkpoint pack: scripts/checkpoint_pack.py -> docs/checkpoint-<date>.md (regenerate ~Dec 20). Key finding: 15-20 accounts do not fit the 2000 free Actions minutes (private repo).
- Mac done mail: mac_done() sends one needs-you issue per IST day with a 3-line summary, 'Mac still needed' after 20:30 IST if steps fail, logs MAC_DONE. Dry output proven; real mail proven at the next in-window short run.

## PROVEN / UNPROVEN table (2026-12-06 08:50 IST, update)
| item | status | evidence |
|---|---|---|
| claude-free live answer | PROVEN (text only) | `claude-free --bare --system-prompt .. --tools ""` with model auto/best-coding (scripts/free_model_pick.py) answered "ok", exit 0. Cause of 401 = inherited desktop env (fixed by env -i). OmniRoute free gateways cap prompts at ~6000 chars and do NOT pass real tool calls (models print them as text; tried auto/kimi, glm, qwen, coding, cfp glm-5.2): no file edits via free models. |
| free_resume launchd auto-switch | PROVEN forced / UNPROVEN real limit | job loaded (com.clipping.free-resume); FREE_RESUME_FORCE=1 run wrote docs/free_resume/<date>.md on branch free/<date> (REPORT mode, no edits, never pushes). The Anthropic-limit probe (regex on `claude -p ok`) has not met a real limit yet. |
| Openverse whoosh download | PROVEN | state/sfx_cache/whoosh_eab8a6e2.mp3, licence in state/sound_sources.json, sound.free_whoosh() decodes it |
| brain stages acting | PROVEN | open trend->style action consumed+closed by hf_panel.pick_style (test) |
| templates + variants | PROVEN | state/templates.json (12), flash_reveal__synthwave loads in hf_panel.custom_beats, tagged in experiments.json |
| YouTube Mac real-Chrome upload | UNPROVEN | needs window 16:30-04:30 IST; --check LOGGED_IN channel=True |

## 2026-12-06 templates, variants, brain acting
- scripts/templates.py: index of 11 beats -> state/templates.json (slots, colours, score); `variant <slug> <recipe|random>` writes pipeline/custom_beats/<slug>__<recipe>.json (rendered like any beat) and tags it in state/experiments.json (made flash_reveal__synthwave). Not done: low-res preview render, automatic weekly variant creation.
- brain: trend->style (picker uses a recipe 80% instead of 40%), publish->early_signals, produce->publish are consumed + closed by their next stage (tested: open action closed by pick_style).

## 2026-12-06 YouTube Track 1 ON (owner typed approval; AGENTS.md exception added)
- Profile ~/.cliphelper-chrome is logged in (--check: LOGGED_IN channel=True). Flag youtube_studio_upload true. First real upload happens in the next Mac helper run inside 16:30-04:30 IST; UNPROVEN until a link lands in post_queue (watch for Google 'Verify it's you' on first upload: if it appears the owner passes it once in that Chrome window, then it should stick). launchd free-resume job loaded; Openverse whoosh cached (CC0, state/sound_sources.json).

## 2026-12-06 claude-free + Openverse
- claude-free 401 FIXED: cause = inherited desktop-app env (CLAUDE_CODE_*, ANTHROPIC_BASE_URL) in the shell; ~/bin/claude-free now ends with `exec env -i ... claude` (backup ~/bin/claude-free.bak). With it auth passes; real answers blocked only by OmniRoute provider circuit_open (cloudflare-playground deepseek) at test time; kimi default hung. UNPROVEN until one headless run answers.
- scripts/free_resume.sh + scripts/launchd/com.clipping.free-resume.plist BUILT, NOT LOADED (owner: `cp scripts/launchd/com.clipping.free-resume.plist ~/Library/LaunchAgents/ && launchctl load ~/Library/LaunchAgents/com.clipping.free-resume.plist`). Runs only inside 16:30-04:30 IST, only when ~/RESUME_FREE.txt is non-empty AND a tiny claude probe says the limit is hit; branch free/<date>, never pushes, limited allowedTools.
- Openverse CC0 SFX: scripts/openverse_sfx.py (search proven, metadata only). `fetch whoosh` downloads one CC0 file (needs the owner's OK to download) -> state/sfx_cache + licence in state/sound_sources.json; sound.py uses it, else synthesized whoosh.

## PROVEN / UNPROVEN table (2026-12-06)
| item | status | evidence |
|---|---|---|
| Hook formulas (18) | PROVEN | 780a028, picker prompt lists them |
| Growth reel built in the cloud | PROVEN | Actions runs 47533525150, 47536723744, 47537635432: QC PASS, queued, uploaded to release growth |
| Style recipes in render | PROVEN | hf_clip.build, growth run with CLIP_STYLE=synthwave PASS, state/style_uses.json |
| Instagram retry boxabl_8JMrfSFQdpo_443 / JbS_23 | PROVEN | post_queue: both have instagram links (15 MB re-encode) |
| ARM link submit | PROVEN | submit_queue *_ig entries done, commits 'ARM: Content Rewards state' |
| ARM draft upload, read-only checks | PROVEN | earlier today |
| YouTube Studio automation | UNPROVEN, blocked | Google 'Verify that it's you' on ARM and on Mac with imported cookies; tracks 1+2 built, need owner steps (entry above) |
| Templates + variants, Openverse SFX, claude-free 401, brain conductor | UNBUILT | next |

## 2026-12-06 YouTube: two hands-off tracks built (both OFF until the owner's one-time steps)
- Track 1 (Mac, real Chrome): dedicated profile ~/.cliphelper-chrome, driven over local CDP port 9223 (YT_REAL_CHROME, scripts/youtube_upload.py start_chrome/--setup). Owner once: `.venv/bin/python scripts/youtube_upload.py --setup`, log in to the channel's Google account, upload any test video in Studio and pass "Verify it's you", close window. Then type the approval sentence; I turn youtube_studio_upload on. mac_helper runs backfill in-window and quits that Chrome afterwards.
- Track 2 (cloud, official API): scripts/youtube_api_upload.py now reads YT_CLIENT_ID/YT_CLIENT_SECRET/YT_REFRESH_TOKEN env; arm_cr.sh sources ~/yt_api.env and runs youtube_backfill when config youtube_api_backfill is true. Owner once: Google Cloud (free project) > enable YouTube Data API v3 > OAuth consent (External, add self as test user) > OAuth client type Desktop > save JSON as secrets/youtube_client.json > `.venv/bin/python scripts/youtube_api_upload.py --login` > paste the 3 values into ARM ~/yt_api.env (mode 600). Unaudited projects force PRIVATE; submit docs/youtube-audit-application.md (needs a privacy-policy page) to unlock public. Private videos very likely do not count for Content Rewards (no public view link); the repo rules say nothing about it, unverified.

## 2026-12-05 YouTube Studio automation: BLOCKED on BOTH ARM and Mac (flag OFF)
- Mac (residential IP, cookies from real Chrome) gets the same Google 'Verify that it's you' dialog right after the file uploads (re-auth for a new automated browser). Not automatable/bypassable. Stray DRAFT videos exist in Studio (boxabl_8JMrfSFQdpo_443, wojo_clip_2): owner may delete. Remaining legit routes: (a) YouTube Data API upload (scripts/youtube_upload API script, private until Google audit, audit draft in docs), (b) owner uploads by hand (existing yt-manual issue flow), (c) owner clicks Next and passes verification once in a headed window (may repeat).

## 2026-12-05 YouTube upload moved to the MAC (owner approved, flag ON)
- Owner typed approval for the Mac route; AGENTS.md exception added. mac_helper exports Studio cookies from real Chrome 'Default' to ~/Library/Application Support/ClippingAutopilot/yt_state.json (refresh every 2 days) and runs youtube_backfill with YT_STATE. ARM no longer uploads. Google 'Verify that it's you' is detected -> yt-login issue. First real upload: see table below.

## 2026-12-05 YouTube ARM upload BLOCKED by Google (flag back OFF)
- ARM got through login, UA, channel chooser and uploaded the file as a DRAFT (boxabl_8JMrfSFQdpo_443, wojo_clip_2 attempts: stray drafts may exist in Studio, owner can delete), then Google shows "Verify that it's you" (new datacenter IP). Cannot be automated or bypassed. Flag youtube_studio_upload set false so no more drafts. Options: owner approves a Mac-side upload (residential IP, same cookies, Playwright chromium + YT_STATE) as a new AGENTS.md exception, or give up on YouTube.

## 2026-12-05 YouTube Studio hands-off (BUILT, OFF, unproven)
- ARM cron (arm_cr.sh) runs youtube_backfill.py with YT_STATE=~/yt_state.json (Studio cookies via scripts/export_yt_session.py, mode 600). Uploads <=3/day, posted clips of last 14 days without a YouTube link (incl. FB-only backlog); link -> post_queue.json + submit_queue.json -> arm submit. Logged out -> state/yt_status.json logged_in:false -> needs-you `yt-login`. Flag youtube_studio_upload is NOW TRUE (owner typed approval 2026-12-05, AGENTS.md exception added); ARM no-ops until ~/yt_state.json exists. Was off until owner logs in (real Chrome, studio.youtube.com), runs `export_yt_session.py --profile "Profile N"`, and types the approval sentence in the worker chat; then add the AGENTS.md exception. Risk: Google may reject cookies from the ARM datacenter IP.

## 2026-12-05 style recipes (queue item 3)
- 15 recipes in state/styles/*.json (mg-styles-15, MIT, audited, settings only, not installed) via scripts/style_extract.py. scripts/styles.py apply <beat> <recipe|random> re-colours a beat's hex colours (bg/accent/text/extra); rgba() colours and fonts untouched (limit). Not yet wired into grow_animations / hf render.

## Where we are (verified 2026-12-03)
- Everything is BUILT and pushed: Mac helper (launchd com.scalemindsetdaily.cliphelper, hourly) does produce -> post ->
  submit -> drafts -> discover -> new-campaign rules (Gemini) -> health -> GitHub-issue alerts -> daily report.
  GitHub Actions: metrics, learn, trends, research brain, engage (comment replies), health, tick (cron-job.org hourly).
- Joined campaigns: jason-wojo, boxabl, dr-guillaume-dulude (rules auto-made from its Google-Doc brief, 2 videos).
- Switches (config/autopilot.yaml): production, growth_build, posting, campaign_scout = all ON. growth.yaml enabled.
- Posting windows (config/posting.yaml): US 12-14 + 17-19 ET = 22:30-00:30 and 03:30-05:30 IST.
- REAL RESULT SO FAR: only clip 1 (Wojo) is posted (IG+FB+YT, Nov 28). Nothing posted since.
  Queues: post_queue = wojo_clip_2, wojo_clip_3 (approved) + 1 BOXABL clip (ready); growth_queue 1 ready.
- Owner's Claude Pro limits are the bottleneck (weekly ran out Nov 29 -> reset Dec 3 01:30). Keep sessions SHORT.
- Hermes Agent (fallback chat) is on Google AI Studio key in its own project "Hermes"; use gemini-3.8-flash
  (gemini-flash-latest gave 503 overload). Local qwen3:8b can't run Hermes (needs 64K context, 16 GB Mac can't).

## Why nothing posted (diagnosed 2026-12-03) — FIX FIRST
1. Mac helper did not run from 2026-11-29 19:17 to 2026-12-03 07:56. pmset battery profile has `sleep 1` (sleeps
   after 1 min on battery). Owner left it unplugged at 70-75% battery -> Mac slept -> no production, no posting.
   On AC, sleep=0 works. Options: owner keeps it plugged (simplest), or `sudo pmset -b sleep 0` while battery >60%
   is NOT possible natively -> keep plugged; or a caffeinate/assertion held by mac_helper while it works
   (`caffeinate -i -w <pid>` around produce/post) — implement this: it keeps the Mac awake ONLY while a job runs.
2. Production far too slow: 1 clip in 10,343 s (2.9 h). Causes: taskpolicy -b (efficiency cores only) +
   lowpowermode on AC + cpu_threads=3 + long BOXABL source. Need balance: keep -b only for render, or drop
   lowpowermode; transcribe with small.en for long sources; cache transcripts. Target <= 15 min per clip.
3. Old Claude posting task (clipping-post-approved, v1) also never ran (Claude app offline). It is now redundant;
   post_next.py on the Mac does posting. Disable it or leave (post_next skips already-posted ids).
4. Owner saw: screen black, then the helper Chrome window opened the 3-campaigns page and closed; CPU "idle 90-99%".
   That was cr_helper (discover/rules) running after wake — normal. The stall was the sleep above.

## Owner wants (unchanged goal, from the first prompts)
Fully automatic clipping business: hunt best campaigns (high budget, many days, low competition, likely viral),
owner only taps Join; system reads rules, makes premium trend-driven clips (motion graphics, psychology hooks),
posts, submits links within 30 min, learns from views/flops, emails only when needed. Many campaigns, no babysitting.
Owner's limits: Claude usage, a fanless MacBook Air M5 16 GB that heats, power cuts in India, no TikTok.

## Mistakes made in the 2026-11-28/29 session (do NOT repeat)
- Burned Claude usage on long chats, re-rendering test reels and screenshots. Owner explicitly said: build systems,
  don't make test videos. Use Bash + short checks; render only when needed; small contact sheets at 0.4-0.6 scale.
- Shipped features "untested live": cr_helper thought it was logged in because /c/discover is public (fixed to
  /c/campaigns); joined-campaign cards are buttons not links (fixed: click "View campaign"); briefs live in Google
  Docs (fixed: export?format=txt). LESSON: test every browser step against the REAL page before saying "done".
- Told the owner "fully automated" before the Mac power/sleep behaviour was verified. LESSON: verify a full night
  (pmset -g log, helper log) before claiming autonomy.
- Over-cooled the Mac (efficiency cores + low power + 3 threads) without measuring speed -> 2.9 h per clip.
  LESSON: change one thing, measure, then decide.
- Join alerts are noisy and stale: Dulude still shown "worth joining" after joining (ranking computed before join;
  GitHub-side alert uses old ranking), and off-niche campaigns (Card Breaks, Eneba, fit 0.35) pass score>=10.
  FIX: recompute `joined` at alert time from campaigns/*/rules.yaml urls; require fit >= 0.6 for join alerts.
- Google blocks sign-in inside Playwright Chrome. Do NOT try to hide automation (refused as detection evasion).
  Content Rewards login works with EMAIL + 6-digit code in the helper window, not "Continue with Google".
  YouTube helper upload is impossible -> YouTube = phone upload from the email (issue) until API audit (task 02).
- Auto-mode classifier blocks: run_scheduled_task for email-sending tasks, widening unattended posting via
  update_scheduled_task. Don't work around; tell the owner.
- Keys pasted in the wrong place twice (a token at the "Press Enter" prompt; a Gemini key at the shell prompt).
  LESSON: when a script prompts, tell the owner the exact prompt text to wait for; clean shell history after.
- Owner gets confused by long multi-step messages. Give ONE action per message, exact button names, short lines.

## Next steps, in order (short session each)
1. DONE 2026-12-03: mac_helper holds `caffeinate -i -w <its pid>` (power.keep_awake) for the whole run, so the Mac
   can't idle-sleep mid produce/post/submit; the assertion ends with the run. Battery rule unchanged (AC or >60%).
   + BRIDGE (same day, after owner's night unplugged at 70-75% failed again): at the end of each run
   power.bridge_to_next_run() holds `caffeinate -i -t 3900` (65 min, detached) if AC or battery >60%, so the Mac stays
   awake until the next hourly run renews it. Week view: plugged = always awake; unplugged >60% = awake, drains to 60%
   then sleeps until charger; lid closed or a reboot needing login still stops it. TO VERIFY after one night:
   `grep -E "caffeinate|post_and_submit|run done" ~/Library/Logs/clipping-helper.log | tail -30` (hourly runs, no gaps)
   and `pmset -g log | grep -E " Sleep | Wake |caffeinate" | tail -40` (no Sleep during a run). Not yet verified live.
2. Speed (changed 2026-12-03, NOT measured yet): dropped `taskpolicy -b` for produce (was E-cores only); sources
   >30 min transcribe with small.en (else medium.en); produce now logs "transcribed N min with X in Ns" and
   "rendered <id> in Ns" into clipping-helper.log (lines "produce|"). Next: read those numbers after 1-2 runs;
   if render still slow, look at render.py. lowpowermode=1 on AC is the owner's setting (sudo pmset -c lowpowermode 0
   is the owner's call if still slow). Target <=15 min/clip. Queue now: 3 new sources need transcription.
3. DONE 2026-12-03: alert_issues.py recomputes joined from campaigns/*/rules.yaml at alert time and needs fit >= 0.6; Dulude/Eneba/Card Breaks issues closed. TradeLens (fit 0.6, slideshows) still alerts.
4. Checked offline 2026-12-03: post_next --dry-run --force -> would_post wojo_clip_2; cr_status logged_in true;
   YouTube fallback = release mp4+thumb -> `yt-<id>` needs-you issue -> owner comments Shorts link -> alert_issues
   adds it to submit_queue -> cr_helper submit. NOT yet seen live: check log after tonight's 22:30 IST window.
   Owner's Mac hours: 16:30-04:30 IST (covers window 1 fully, window 2 only 03:30-04:30).
5. docs/tasks/01-graphics-upgrade.md (Hermes or Claude), docs/tasks/02-youtube-api-audit.md.
   PARTLY DONE 2026-12-03: docs/viral-formats.md (7 formats from our scout + web research). New "looks"
   (caption + hook skin) in pipeline/hf_clip.LOOKS: clean_blue (old default, control), pop_banner (pinned hook
   banner + word-pop yellow captions), zoom_hook (tiny-text zoom hook + word-pop green). produce.py picks one per clip
   weighted per campaign from state/look_weights.json, passes `render.py --look`, stores `look` on the queue item;
   learn.py nudges per-campaign look weights (2 mature clips per look, 0.5-2.0). Sample: work/look_test/.
   pop_banner APPROVED by owner 2026-12-03 (QC 0 fails). zoom_hook rendered (QC pass, 2 warns: weak frame 0) - owner: keep, let views decide. Task 01 steps 1-4 (easing, depth, new beats) still open.
6. DONE: IG reel DfRkwRHI0QP = ad for "Graphify" (codebase -> knowledge graph, claims 71x fewer tokens). Not
   installed: our usage goes on long chats/screenshots, not code rereads; claude-mem already covers memory. Real
   savers: one item per session, keep START HERE short, no screenshots, smaller model for small checks.
8. 2026-12-03 13:30 check (main clipping session): ~/scripts/tmp/clip_mistakes.txt was EMPTY (nothing to merge). Helper run 12:57 live,
   caffeinate held (pids 898/905), bridge logged; a produce render is running now (hyperframes 13:28). Log gap 08:58->12:57 (no
   hourly lines; cause unknown - lid/sleep or long produce). Posting window opens 22:30 IST tonight: next check = tail
   ~/Library/Logs/clipping-helper.log after it (expect post_and_submit with a real post). Speed numbers still not read.
8. 2026-12-03 COMPETITOR BENCHMARK: docs/competitor-benchmark.md. Rivals open on footage + a black headline bar held
   all clip; ours opened on a dark text card. New look `headline_bar` (hf_clip.LOOKS: face_first + bar) APPROVED by owner 2026-12-03:
   in produce.py LOOK_DEFAULT at weight 1.5 (others 1.0); learn.py adjusts per campaign from views.
   Open gaps: no music/SFX, no real B-roll/arrows.
   trend_scout.py now also scans rival clippers per joined campaign (`--rivals`, creator.names[0], own channel
   skipped) -> state/trends/<date>.json "rivals" + .md table; trends.yml runs every 3 days.
9. 2026-12-03 13:45: took over all clipping work. Benchmark (docs/competitor-benchmark.md) + headline_bar look DONE. Open gaps: music/SFX bed
   (needs royalty-free source + per-campaign music rules), real visuals/B-roll over glass cards. health --local = 2 [auto] issues
   (wojo_clip_2/3 stuck 4+ days) = just the sleep outage; clears if tonight's 22:30 IST post works. needs-you: only TradeLens join (owner's call).
10. 2026-12-03 owner: wants NOTHING dependent on Claude/Mac. See docs/CLOUD_PLAN.md (tested limits, build order). Done: free-LLM chain
   (Groq/Cerebras/OpenRouter after Gemini, needs owner keys). Next: owner adds keys; cloud producer; trend->animation recipes (Roblox-style); PLAYBOOK.md.
11. 2026-12-03 DONE: OmniRoute tier 1 in ask(); trend_scout now saves animation_idea/headline_pattern/look per viral Short to
   state/animation_ideas.json and knowledge.digest() feeds the top 5 to the planner (tested: stick-figure race, 3D blocky story).
   GitHub-Actions-only plan + minutes budget in docs/CLOUD_PLAN.md. NEXT: Mac fetch job -> release `sources`; cloud-produce.yml.
12. 2026-12-03 CLOUD PRODUCER (built, off: autopilot.yaml cloud_production:false): Mac scripts/fetch_sources.py -> release `sources`;
   .github/workflows/cloud-produce.yml (workflow_dispatch force=true to test) downloads, transcribes (small.en, 4 threads), picks, renders,
   QCs, uploads clip to release `clips` (item.uploaded) and commits queues; post_next fetches uploaded clips. Run 1: medium.en = 19 min per
   15-min source (too slow) -> switched to small.en; render+queue still UNVERIFIED in cloud (check next run). Flip the switch after one clean run,
   then add to tick.yml. Also: docs/PLAYBOOK.md (reusable), animation ideas feed the planner, Groq key set (local + GH secret).
7. Weekly Claude usage plan: one short "check + fix" session per day max; heavy building only right after reset.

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
