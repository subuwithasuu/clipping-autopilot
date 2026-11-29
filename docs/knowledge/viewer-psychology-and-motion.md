# Viewer psychology + motion design: the rules our engine follows

Read by pipeline/plan_edit.py and pipeline/hook_critic.py before every clip (the digest at the bottom), and
extended weekly by the research brain (scripts/research_brain.py + Claude task clipping-trend-research).
Evidence levels: [A] peer-reviewed / classic research, [B] consistent industry data, [C] single vendor claim.

## 1. Why people stop scrolling (first 0-2 s)
- **Orienting response / pattern interrupt** [A]: sudden visual change (motion onset, scale jump, colour flip,
  cut) triggers an automatic attention shift. -> Frame 0 must differ from the feed: bold text block, motion
  already happening, a face mid-expression. Never open on a static wide shot or a logo.
- **Bayesian surprise** (Itti & Baldi 2009) [A]: attention goes to what changes our expectations, not to what is
  merely loud. -> Open with the unexpected claim/number, not with volume or effects.
- **Self-relevance** [A]: people attend to things about themselves (cocktail-party effect). -> "you"/"your"
  framing, a concrete number the viewer maps to their life ("$3M-$7M a year" > "successful businesses").
- Most drop-off happens in the first 1-3 s on every platform [B; exact % are vendor data, e.g. OpusClip].

## 2. Why people keep watching
- **Information-gap theory** (Loewenstein 1994) [A]: curiosity = a felt gap between what we know and want to
  know; it needs a SPECIFIC gap. -> Open loop: pose the precise question early, pay it off near the end.
- **Zeigarnik effect** [A, debated strength]: unfinished things stay in mind. -> Lists announced up front ("3
  things"), progress bar, a checklist that fills one item at a time.
- **Segmenting + signaling** (Mayer, multimedia learning) [A]: people learn/stay better when content comes in
  small chunks and the key element is highlighted. -> One idea per beat; highlight the spoken key word; change
  the visual every 2-4 s.
- **Temporal contiguity** (Mayer) [A]: graphic and narration about the same thing must appear TOGETHER. -> Beats
  are anchored to the word index where the idea is spoken (plan_edit does this). Late graphics hurt.
- **Redundancy / coherence** (Mayer) [A]: decorative extras and full on-screen transcripts competing with speech
  reduce understanding. -> Graphics show the STRUCTURE (number, comparison, steps), not the same sentence again;
  no decoration that carries no meaning.
- **Dual coding** (Paivio) [A]: words + matching image are remembered better than either alone. -> Numbers as
  counters, comparisons as bars, processes as flows.
- **Peak-end rule** (Kahneman) [A]: experiences are judged by the peak and the end. -> One clear peak (the payoff
  line + its graphic landing) and a clean end on the loop line; never fade out on filler.
- **Reward prediction** [A]: small "landings" (counter hits its number, check mark appears) are satisfying. ->
  A landing every few seconds.

## 3. Why people share / follow
- **High-arousal emotions** (awe, amusement, surprise, also anger/anxiety) drive sharing (Berger & Milkman 2012,
  NYT most-emailed study) [A]. Positive high-arousal is safest for brands. Low-arousal (sad, calm) is shared less.
- **Social currency** (Berger, *Contagious*) [A/B]: people share what makes them look smart/in-the-know. ->
  "insider" numbers, counter-intuitive takes, frameworks.
- **Follow intent** comes from expecting MORE of the same value. -> consistent page promise ("daily business
  & mindset clips"), series formats ("Part 2"), a recognisable look.

## 4. Motion design rules (for graphics that feel premium, not "square box" templates)
- **Hierarchy in time** [B]: animate the most important element first; supporting elements follow 80-150 ms later,
  smaller moves. The eye must know where to look at every moment.
- **Easing** [A, Disney 12 principles: slow in/slow out]: nothing moves linearly except ambient drift. Entrances:
  fast-out (expo/power3.out), 250-450 ms; exits faster (150-200 ms, ease-in). Overshoot (back.out) only for
  small "pop" elements, never for big text blocks.
- **Anticipation + follow-through** [A, Disney]: tiny counter-move before a big move, settle after. Squash on
  impact for slams.
- **Continuity across cuts** [B]: the next shot continues the previous motion direction (match the vector);
  transitions carry the eye to where the next element appears.
- **Depth and material** [B]: layers (background grid / glow / content / captions / grain) moving at different
  speeds give parallax; light sweeps and glows make flat shapes read as objects. Avoid flat rectangles with no
  depth, no texture, no light: that is the "square box" look.
- **Organic shapes + real objects** [B]: icons, illustrated objects, 3D-ish forms, photos/cut-outs of the thing
  being talked about beat abstract boxes. (Engine wishlist: icon library, 3D objects, segmentation cut-outs.)
- **Typography** [B]: 1 display face + 1 text face; key word in accent colour; never more than ~7 words on screen
  at once; text sits in safe zones (top 12%, bottom 20% are covered by app UI).
- **Restraint** [B]: too many animated captions/effects make serious content feel cheap (several 2026 sources).
  Business/psychology campaigns: premium-minimal; gaming/meme campaigns: chaotic is the format.

## 5. Domain formats seen in 2026 (kept current by the research brain)
- **Brainrot / Roblox-style** [B]: absurdist, meme-dense, fast edits over gameplay with trending audio; highest
  engagement of Roblox content in one 2026 report. Fits gaming/meme campaigns only, never B2B brands.
- **GTA 6 wave** [observed on Content Rewards 2026-11-28: 24 live GTA 6 campaigns, ~$60K left]: gaming clips,
  memes, logo/sound placements. Needs a separate gaming page (do not mix into Scale Mindset Daily).
- **Faceless explainers + kinetic text** [B/C]: strong on TikTok/Shorts; our kinetic_text + graphic_full layouts.
- **Podcast clips that teach ONE idea** [B]: outperform broad motivational clips; open on the result/conflict/claim.

## 6. Why videos FAIL (check every flop against these)
1. No specific gap in the first 2 s (generic opener, greeting, context-setting). 2. Payoff missing or too early
(nothing left to wait for). 3. Visual static > 4 s. 4. Graphic doesn't match what is being said (contiguity).
5. Text unreadable (too small, too long, in UI zones, low contrast). 6. Topic irrelevant to the account's
audience (niche mismatch -> distribution to the wrong people). 7. Posted at the wrong time for the target country.
8. Low-arousal emotion. 9. Looks like a template/repost (platforms down-rank unoriginal content).

## DIGEST (prompt-sized; keep under 1,200 characters)
Frame 0 = unexpected, specific, self-relevant claim on screen (works muted). Open a precise question early, pay
it off late; end on the loop line. One idea per beat; visual change every 2-4 s; graphic appears exactly when its
idea is spoken; graphics show structure (numbers, comparisons, steps), not repeated sentences. Landing moments
every few seconds. High-arousal positive emotion. Motion: most important element first, eased (fast-out 250-450
ms), depth via layers/light, no flat template boxes, max ~7 words on screen, keep out of top 12% / bottom 20%.
Match the campaign's world: premium-minimal for business, chaotic/meme for gaming.

## Weekly additions

- 2026-11-29 [C] OSF preprint "The Science of the First Three Seconds" analyses 46,605 TikTok hooks (opening line of text/speech) across 20+ categories for emotional tone and rhetorical style; only the abstract was visible, so no effect sizes yet — check full text before using. https://sciety.org/articles/activity/10.31235/osf.io/rj2mz_v1
- 2026-11-29 [B] Clutch consumer survey (Nov 2025): 95% watch short-form regularly, 71% daily, but only 9% say they give full attention — design for partial attention (muted-readable text, visual change every few seconds). https://clutch.co/resources/what-makes-viewers-watch
