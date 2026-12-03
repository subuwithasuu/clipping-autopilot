# Mistakes log (read before working; each entry = rule that prevents a repeat)
Newest last. Dedupe. One line each: what went wrong -> rule.

- 2026-11-29..12-03: Mac slept on battery (pmset `sleep 1`) so nothing ran for 4 days -> hold a caffeinate assertion only while a job runs; keep Mac plugged.
- 2026-12-03: Production took 2.9 h per clip (taskpolicy -b + lowpowermode + long source) -> target <= 15 min; keep -b for render only; cache transcripts.
- Sessions ran out of Claude usage mid-work and work was split across many chats -> ONE clipping session; HANDOFF.md + this file are the only memory between sessions.
- 2026-12-03: assumed cloud runners could download YouTube sources -> YouTube bot-blocks GitHub IPs; test the risky step on the real runner before designing around it (docs/CLOUD_PLAN.md).
