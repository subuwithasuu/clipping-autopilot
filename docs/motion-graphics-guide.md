# Motion graphics + retention guide (v2, 2026-11-27)

Owner's brief: clips must not be "just a cut with subtitles". Every clip gets animated infographics and motion
graphics, and every edit decision serves retention (people stay, platform pushes it). Campaign rules.yaml still wins
(Wojo: professional B2B, brand-congruent; BOXABL: show the whole home).

Sources studied (privately, techniques only, nothing copied): owner's reference reels (touchscreen explainer,
split-screen tech explainers, pixel-art medical explainer), Zane Hoyer's "Premium Animations" prompt doc (Reel
Style 1/2), Vane Motion's After Effects reel tutorial, Snapchat × Neuro-Insight emotion study.

## Formats for talking-head clips (rotate them)
1. **Split-screen info panel** (default for podcasts). Top ~45%: animated graphic panel on a dark tinted background.
   Bottom ~55%: speaker, face-tracked. Captions sit on the seam. The panel changes every 2–3 s: stat counters,
   comparison bars, keyword cards, arrow flows, checklists, quote cards.
2. **Big word behind the speaker.** Huge keyword or number behind the person (person cut out with a segmentation
   matte), head overlapping the bottom of the letters, soft accent backlight.
3. **Punch-in + side text.** Crop ~1.9× with the speaker off-centre; two-line text on the open side (outline draw-on,
   then glowing wipe).
4. **Full-graphic beat.** Audio continues while the screen is a single graphic for 1.5–2.5 s (the number, the
   diagram, the object that stands for the point).
5. **End card.** Follow-style CTA with a button press state change (only where the campaign allows a CTA).

## Motion vocabulary (never a plain slide-and-fade)
- Springs with visible overshoot for pops (UI f ≈ 2.2 Hz, damping ≈ 0.45); heavy objects f ≈ 1 Hz, damping ≈ 0.7.
- Numbers: odometer roll with motion blur, then settle; count-ups on rings/bars that fill with a moving shine.
- Words: letter slam (scale 1.7 → 1 with blur and a tiny squash), per-word rise out of blur (stagger 30–90 ms),
  outline stroke draw-on then fill, glowing-edge wipe, sheen sweep after a word lands.
- Captions: one line, white, bold, crisp drop shadow, word-by-word rise; one accent-coloured key word.
- Camera never still: slow push-in, punch-ins on emphasis, slight parallax between graphics and footage.
- Cuts: ~0.2 s zoom-blur with a soft accent light streak; next shot continues the previous motion direction.
- Nothing is dead: idle drift, breathing glow, fine grain.
- Sound design: one soft swish per gesture, a tick on landings, impact on the key number; effects under the voice,
  true peak ≤ −1 dBTP. (Only licensed/CC0/self-made SFX.)

## Look
Near-black tinted toward ONE accent colour (default brand blue #2563EB / #60A5FA), white type, accent used sparingly.
Display: heavy condensed (Anton) for big words; clean sans (Lato Black) for labels and captions. Minimal: one idea
per beat, lots of negative space.

## Retention rules (psychology)
1. **0–2 s:** a visual pattern interrupt plus the hook line/number on screen from frame 0 (works muted).
2. **Curiosity gap:** pose the question or the surprising number early; pay it off at the end (open loop).
3. **Change every 2–3 s:** a new graphic, punch-in or cut resets attention; no static stretch > 3 s.
4. **Personal relevance:** "you" framing and concrete numbers the viewer maps to their own life.
5. **Positive, aspirational emotion** beats negativity for engagement and sharing (Snapchat/Neuro-Insight found
   engagement and brand recall rise with happy, personally relevant moments); end on a win, an insight or a laugh.
6. **Reward moments:** a satisfying landing (counter hits its number, check mark, bar fills) every few seconds.
7. **Loop ending:** last line connects back to the hook so replays count.
8. **No fake hooks:** every graphic restates what is actually said (truth check stays on).

## Pipeline mapping
- Gemini plans the graphic beats per clip (type, text, numbers, timing) from the transcript → `beats.json`.
- `pipeline/hf_panel.py` (default since 2026-11-28) turns the beats into a HyperFrames composition (HTML + GSAP,
  vendored in assets/vendor) and renders the 1080x864 top panel: odometer reels, ring fill, bars with shine,
  SVG flow/check draw-on, zoom-blur cuts with a light streak, grid drift, glow, grain, progress bar. render.py
  stacks it over the speaker band (`--layout split --beats B.json`; `--panel pil` = old `graphics.py`).
  Frame 0 shows the hook fully readable (it's the thumbnail). Sample: campaigns/jason-wojo/clips/hf_2.mp4.
- HyperFrames / Remotion are for premium one-off pieces and the long-form documentary channel
  (`cartoon-3d-short` skill for animated story shorts).

## Engine v3 (2026-11-28): formats, not a fixed layout
Owner: "half face, half graphic is not good unless the campaign requires it; follow what's trending".
- Default engine `pipeline/hf_clip.py` renders the whole clip in HyperFrames and switches layouts with the speech.
- `pipeline/plan_edit.py` chooses the format per clip from `config/formats.yaml`, which the weekly trend scout and
  the weekly web-research task keep current. Campaign limits go in rules.yaml:
  `format: {allowed_layouts: [...], face_min_share: 0.55, notes: "..."}`.
- Ideas the engine can't render yet are collected in `docs/engine-wishlist.md` (e.g. big word behind the speaker
  needs person segmentation).

## Skill-sourced numbers (2026-12-04)
Full table with the source skill per rule: docs/motion-graphics-guide.skills.md. Engine changes from it: stagger cap `SG()`, 70% exits, sine drift + tilt,
parallax, motion QC gate in pipeline/frame_qc.py (frozen picture fails, end-on-rest warns), sound at -14 LUFS with bed/SFX profiles.
