# Task 01: upgrade the motion graphics (for Hermes / any agent)

Goal: clips must look premium and trend-driven, not "square box" templates. The automatic editor is
pipeline/hf_clip.py (layouts + captions) using beat templates from pipeline/hf_panel.py (beat_html, CSS, JS).
Skills to learn from (read their SKILL.md + references, do NOT run their installers):
~/.claude/skills/motion-design, motionmaxxing, anidoodle, huashu-art-motion, reanimate;
docs/knowledge/viewer-psychology-and-motion.md and docs/knowledge/motion-design/*.

Do, one small step at a time, testing each:
1. Easing/timing: apply the timing-easing tables (motion-design) to hf_panel.JS entrances/exits/staggers.
2. Depth: add layered parallax + light sweep + subtle 3D tilt (CSS perspective) to cards (no flat rectangles).
3. New beat types in hf_panel.beat_html: "icon" (inline SVG icon library, MIT/CC0 only), "timeline", "ranking",
   "before_after", "map_pin". Add them to plan_edit.py BEAT_PROPS enum + prompt.
4. Hand-drawn annotation layer (circle/underline/arrow on the speaker) using an SVG stroke draw-on.
5. Test: `.venv/bin/python pipeline/hf_panel.py work/beats_2.json 22 work/t.mp4 --project work/hf_t` then
   `cd work/hf_t && npx -y hyperframes lint` (0 errors) and make a contact sheet; full clip test:
   `.venv/bin/python pipeline/render.py campaigns/jason-wojo/source/qTlipFxrPPs.mp4 work/moments.json 2 work/t2.mp4
   --style bold_line --rules campaigns/jason-wojo/rules.yaml --plan work/engine_test.plan.json` then
   `.venv/bin/python pipeline/frame_qc.py work/t2.mp4` must PASS.
Never post test clips. Commit each working step with a clear message; update HANDOFF.md at the end.
