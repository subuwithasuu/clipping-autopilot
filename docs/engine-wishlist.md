# Engine wishlist
Trending patterns the engine cannot render yet (added by the weekly trend research task).

- 2026-11-28: big keyword BEHIND the speaker (needs person segmentation matte, e.g. MediaPipe selfie segmentation) — from motion-graphics-guide format 2.
- 2026-11-29: multi-lane race / simulation ("WHO REACHES THE TOP?", 11-24M views) — sources: https://www.youtube.com/shorts/xBqCZDzFmog , https://www.youtube.com/shorts/bcJZ7HANeNY — needs a simple 2D physics/lane-race renderer (e.g. matter.js in HyperFrames, seek-safe) driven by the speaker's points ("4 ways to $1M").
- 2026-11-29: radar/spider chart that morphs (score shrinking) — source: https://www.youtube.com/shorts/qeeiNN345Bw — needs a radar-chart graphic in graphic_full (SVG polygon tween); bar/gauge version already usable via score_meter.
- 2026-11-29: 3D animated object explainer (rotating 3D model + big title) — source: https://www.youtube.com/shorts/JY0-DxvTJKE — needs a three.js scene layer in graphic_full with simple primitives/GLB.
- 2026-11-29 tool candidate: OpenMontageInc/OpenMontage (84k*, AGPL-3.0, claude_skill) — full production system with a motion-graphics skill; mine its scene/motion recipes for ideas, but AGPL means do not vendor its code into the engine.
- 2026-11-29 tool candidate: MoussaabBadla/claude-motion-studio (11*, MIT) — Remotion project with motion-decision + render skills; small/young, read its motion-decision skill for rules only.
