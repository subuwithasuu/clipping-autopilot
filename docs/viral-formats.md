# Viral formats for podcast / creator clips (2026-12-03)

Sources: our own YouTube scout (state/trends/2026-12-03.json, 2026-11-29.json: outlier Shorts with views/subs and
Gemini's hit-vs-flop contrasts), web research (state/trends/web-2026-11-29.md) and docs/knowledge/. Public pages and
the YouTube Data API only. Directional, not proof: our own views decide (see "How the system learns" below).

Rule that every hit/flop contrast agreed on: **the first 2 s must state a stake or a mystery, readable muted.**
Educational intros ("Today we talk about...") flop.

## 1. Headline banner + word-pop captions  -> look `pop_banner` (wired)
- Hook (0-1 s): one bold line pinned above the speaker for the whole clip ("He lost $2M doing this"), speaker
  already mid-sentence.
- Captions: 1-3 words, ALL CAPS, the spoken word pops (scale 1.15, yellow), money/numbers green.
- Motion: banner slides down at 0 s and stays; micro punch-ins on key words; no boxes over the face.
- Pacing/length: cut every 2-4 s, 25-45 s.
- Psychology: context for mid-scroll viewers who land at any second; framing as a story (narrative transport).
- Examples: https://www.youtube.com/shorts/qeeiNN345Bw , https://www.youtube.com/shorts/dmCePAkpW08 ,
  https://www.youtube.com/shorts/HVwaU8K39kY (podcast clip, 1.3M).

## 2. Tiny-text zoom hook  -> look `zoom_hook` (wired)
- Hook (0-1.2 s): the hook line starts tiny and rushes to full screen; white flash into the speaker.
- Captions: word-pop, green accent.
- Psychology: curiosity gap (the eye must resolve the text) + a big motion event on frame 1 (pattern interrupt).
- Examples: Later "small text zoom" trend (https://www.later.com/blog/instagram-reels-trends ), scout outliers
  https://www.youtube.com/shorts/JY0-DxvTJKE.

## 3. Clean box captions (current default)  -> look `clean_blue` (control)
- Blue highlight box on the spoken word, kinetic hook card when the plan opens with kinetic_text.
- Kept as the control so learning can see whether the new looks actually beat it.

## 4. Stakes-first cold open (already a hook style: `cold_open`)
- Open on the most dramatic line from later in the clip, flash, then context. "Your first step could kill you"
  beat a whimsical story intro by 800x (https://www.youtube.com/shorts/M0v05PZ9dsg vs flop in the 12-03 contrasts).

## 5. Big question title open (format `question_title_open`)
- "WHY DO RICH PEOPLE...?" huge for 1.5 s, answer unfolds. Open loop + search keyword.
- Example: https://www.youtube.com/shorts/JY0-DxvTJKE.

## 6. Explainer cutaways / stat slam (formats `explainer_cutaways`, `stat_slam`)
- Talking head; every 5-8 s a full-screen graphic (number odometer, flow, compare) while the voice continues.
  Never 8 s without a visual change. Example: https://www.youtube.com/shorts/M0v05PZ9dsg (3D breakdown, 2.9M).

## 7. Versus / contrast framing (hook text pattern)
- "Google CEO vs stock trader", "Motivation vs Discipline vs Obsession". Two sides = instant stakes.
- Examples: https://www.youtube.com/shorts/9pOcUGpQ_BM , https://www.youtube.com/shorts/MpvfeCUz9HA (800k).

## What is wired where
- Hook styles (cut structure): cold_open / bold_line / open_loop, pipeline/pick_moments.py, weights in
  config/hooks.yaml (global, learn.py).
- Formats (graphic plan): config/formats.yaml, chosen by pipeline/plan_edit.py, refreshed by trend_scout.py.
- Looks (caption + hook skin, NEW): `LOOKS` in pipeline/hf_clip.py = clean_blue, pop_banner, zoom_hook.
  scripts/produce.py picks one per clip, weighted per campaign from state/look_weights.json (default 1.0 each),
  passes `--look` to render.py and stores `look` on the queue item.
- How the system learns: scripts/learn.py (learn workflow) scores clips vs platform median, then nudges each
  campaign's look weights (needs 2 mature clips of that look in that campaign; bounded 0.5-2.0), same rule as
  hook style weights.

## IG explore sweep 2026-12-04 (research/ig-trends/sweep_2026-12-04.md; likes only, weak evidence)
- Question hook as line 1 ("What is the first mistake in your life?") + "X vs Y" / "0% vs 100%" comparisons -> before_after / ranking beats.
- "Which country has the best ...?" ranking format -> ranking beat. Looping satisfying simulation / aura VFX -> custom beats via scripts/grow_animations.py.
