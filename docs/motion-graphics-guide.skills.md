# Motion rules ported from the installed skills (2026-12-04) — source per rule

Where each rule came from (so we know what to trust) and where it lives in the engine.

| Rule (number) | Source skill | Engine |
|---|---|---|
| Entrance = ease-out, exit = ease-in, on-screen = ease-in-out, ambient loops = sine; exit = 65-75% of entrance duration | motion-design (timing-easing-tables.md) | hf_panel.JS: entrances expo/back.out, exits power3.in 0.22 s vs 0.32 s entrance, drift sine.inOut |
| Durations: card enter/exit 200-350 ms, page transition 400-600 ms, dramatic reveal 600-1200 ms, ambient 2-20 s | motion-design | beat entrances 0.32-0.6 s, count-ups 0.9-1.1 s |
| Stagger: median sibling gap 3 f (0.1 s), 56% exactly 1 f; gap ~ half the move length | motionmaxxing (measured from 53 pro films) | hf_panel `SG()` |
| Stagger cap: items x stagger <= ~0.5 s so an arrival reads as ONE beat | hyperframes-animation | hf_panel `SG(n, g)` on node/word staggers |
| Scale pushes >= 5%: median 1.46x; pulls mostly ease-in | motionmaxxing | hf_clip punch-ins stay 1.07 (talking heads); bigger push only on graphics |
| Dead frames: > 3 flat frames in a row fails; real films move on ~99% of frames | motionmaxxing look.py G0/G2 | frame_qc.py: freezedetect gate (fail >= 0.9 s frozen) |
| Never end on rest: land on the beat and breathe, or end in motion | motionmaxxing, anidoodle | frame_qc.py warns when the clip ends on a held frame |
| Cut on motion, never on rest; scenes start already moving | motionmaxxing | beats enter mid-move (expo.out from blur/scale) |
| Depth: 2-3 planes (cropped/blurred foreground, lit subject, quiet background), parallax in camera moves, grain/texture, atmosphere layers 2-5 per scene | motionmaxxing, hyperframes-creative | glow/grid parallax opposite to drift, grain, perspective tilt (hf_panel) |
| One saturated hue per film + at most one signal colour; neutrals otherwise | motionmaxxing (corpus M913-M974) | blue accent + yellow annotate/stat signal only |
| Deterministic only: one paused timeline, no Math.random/Date/setTimeout, count-ups tween a proxy via onUpdate (seek-safe) | motion-graphics, hyperframes-animation, motionmaxxing | custom beats validated (grow_animations.py forbids them); oxygen_gauge uses proxy |
| Two tweens must not touch the same property of the same element (put one on a parent) | motionmaxxing | follow when writing beats |
| Title-safe >= 80 px; never position:absolute top:Npx on a content container | motion-graphics | beat containers use flex centring, .cb max sizes |
| Highlights are swept ON (scaleX 0->1, stroke draw), never pre-applied | motion-graphics | annotate beat draws circle/underline/arrow |
| Phone safe zones 9:16: platform UI covers the edges | anidoodle | captions at 68% height, headline bar inside top 330 px |
| Loudness -14 LUFS integrated, -1 dBTP; music/SFX bed 5-10 dB under the voice; SFX locked to hits | motionmaxxing mix.py, cartoon-3d-short STYLE_BIBLE | render.py loudnorm I=-14; sound.py bed 0.09 / whoosh 0.18 (profiles learned from views) |
| Camera holds ~80% of frames; moves are ease-out bursts (peak speed first frame) | cartoon-3d-short | entrance expo.out |
| Easing equivalents: easeOutExpo = expo.out, easeOutQuint = quint/power4.out, easeOutBack(1.7) = back.out(1.7), material = power1.inOut | reanimate | used as the vocabulary |
| Match check: start/end timing error <= 0.08 s, stagger gaps within 0.04 s, mean frame mismatch <= 2% | reanimate | not used (we do not clone) |
| Beat length 1.5-3.5 s (a beat that must be read ~3 s; 5-7 words 2-2.5 s) | hyperframes-creative | plan_edit prompt: change every 2-4 s |
| Anti-patterns: page chrome (counters, brand corners), letter-typed headlines with caret, vibe-coded zinc cards, 7 s hold on one card | motionmaxxing lint.mjs G5 | avoid; checklist for new beats |
| Anticipation: scale to 0.97 for ~50 ms before a hit; overshoot 15-30% only for energetic, 0-3% for premium | motion-design | stat landing pulse |

Skills read for numbers: motionmaxxing, motion-design, anidoodle, cartoon-3d-short, reanimate, hyperframes (animation, creative, keyframes, motion-graphics), huashu-art-motion (Chinese; only perf/loudness rules found: align integrated LUFS and true peak, <= 150 ms/frame render). Not installed here: remotion-markup, remotion-best-practices, remotion-* (skills listed but no files found).
| Frame-driven only (useCurrentFrame + interpolate); Easing.bezier(0.16,1,0.3,1) entrances; spring damping 200 = smooth no-bounce, lower damping = bounce | remotion-markup, remotion-best-practices | same as our seek-safe GSAP timeline; expo.out = bezier(0.16,1,0.3,1) |
