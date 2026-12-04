# Mistakes log (read before working; each entry = rule that prevents a repeat)
Newest last. Dedupe. One line each: what went wrong -> rule.

- 2026-11-29..12-03: Mac slept on battery (pmset `sleep 1`) so nothing ran for 4 days -> hold a caffeinate assertion only while a job runs; keep Mac plugged.
- 2026-12-03: Production took 2.9 h per clip (taskpolicy -b + lowpowermode + long source) -> target <= 15 min; keep -b for render only; cache transcripts.
- Sessions ran out of Claude usage mid-work and work was split across many chats -> ONE clipping session; HANDOFF.md + this file are the only memory between sessions.
- 2026-12-03: assumed cloud runners could download YouTube sources -> YouTube bot-blocks GitHub IPs; test the risky step on the real runner before designing around it (docs/CLOUD_PLAN.md).
- 2026-12-04: oracle_grab.py died after 00:36 (Mac slept) and nobody noticed for 15 h -> after starting a long-running background job, record how to check it is alive (pgrep -fl oracle_grab) and re-check at every session start.
- 2026-12-04: bound the user's Chrome tab for the IG sweep without checking which page it showed (it was claude.ai/chrome/installed) -> ask the user to open instagram.com in the active tab BEFORE 'opencli browser --session mine bind'.
- 2026-12-04: run 8 ended 'success' with 0 clips: Gemini quota out + Groq 429, CEREBRAS/OPENROUTER secrets empty -> check the Produce log for 'done: N new clip(s)', not run conclusion; add free Cerebras/OpenRouter keys as secrets (owner).
- 2026-12-04: 2 items (wojo_clip_3, boxabl_8JMrfSFQdpo_443) stuck in post_queue.json for 4+ days -> check posting task runs (Scheduled > clipping-post-approved) and Content Rewards draft status; add alerting for stuck items
- 2026-12-04: cloud-produce 'Save queues' did git add of 3 named files with '|| true': one missing file made the whole add fail silently, so a QC-passed clip's queue entry was lost with the runner (clip sat orphaned in release 'clips') -> use 'git add -A state/' and, after any cloud run, verify the new id appears in state/*_queue.json on main.
- 2026-12-04: added a placeholder (__CUSTOM__) to hf_panel.JS but hf_clip.py reuses that JS and did not fill it -> every hf-engine clip would break (cloud run 10 made 0 clips); when changing a shared template, grep every importer (grep -n 'hf_panel\.' pipeline/*.py) and run one full render.py test before pushing.
- 2026-12-04: fallback LLM (nemotron/gpt-oss) returned JSON without 'words' and pick_moments crashed with KeyError, losing the whole source -> never index model JSON directly; validate required keys, retry, then default.
- 2026-12-04: yt-dlp on the Mac now fails with 'pass cookies' (YouTube bot check) for all new sources -> sources already in release 'sources' keep working; new ones need the owner's decision (own exported cookies file, or manual download). Do not try to evade the bot check.
- 2026-12-04: tried to bulk-summarise 1 MB of skill docs with offload.py: every provider failed (no keys, ollama timeouts on 5 parallel jobs) -> grep the numeric lines (ms, ease, dB, stagger, never) first, read ~60 lines per skill, and run local-model jobs one at a time.
