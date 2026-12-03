# Transfer from the old main chat (2026-12-03) — read with HANDOFF.md "START HERE"

The old main chat is retired (context full). Everything durable is in HANDOFF.md; this file lists only what is open.

## Open, in order
1. FIRST LIVE POST: config/posting.yaml now has a US-morning window 07:30-09:30 ET = 18:00-20:00 IST (owner at the
   Mac). post_next --dry-run --force -> wojo_clip_2. Check after 20:00 IST:
   `grep -E "post_and_submit|caffeinate|bridge|run done|produce\|" ~/Library/Logs/clipping-helper.log | tail -30`
   and campaigns/jason-wojo/posted.csv + state/submit_queue.json. Earlier root cause of "nothing posted": lid closed
   (pmset "Clamshell Sleep") -> helper never ran in the 22:30-00:30 / 03:30-05:30 IST windows.
2. Speed fix unmeasured: read "produce|" lines (transcribe/render seconds) after the next production run; target
   <=15 min per clip. Owner's lowpowermode=1 on AC may need to go (owner's call: sudo pmset -c lowpowermode 0).
3. Competitor benchmark + engine upgrade: this session's brief (benchmark other clippers in Wojo/BOXABL/Dulude, gaps
   in docs/competitor-benchmark.md, upgrade hf_clip/hf_panel/plan_edit, ONE side-by-side sample for owner approval
   before it becomes default, automate competitor search in trend_scout).
4. Looks: pop_banner APPROVED; zoom_hook kept (weak frame 0, let views decide); clean_blue = control.
5. YouTube auto-upload: docs/tasks/02-youtube-api-audit.md (still open).
6. All 4 Claude scheduled tasks are PAUSED by the owner. Daily running = GitHub Actions + Mac helper only.

## Owner's to-do (tell them in short lines)
- Today 18:00-20:00 IST: Mac on, plugged in, lid OPEN (closing the lid stops everything).
- Approve or redo the side-by-side sample from the benchmark session.
- Emails: YouTube upload (download, upload, paste Shorts link as a comment), "Worth joining" (tap Join),
  "Logged out" (run the command in the email).
- Hermes fallback when Claude is out: Terminal `cd ~/pro\ edit/clipping-autopilot && hermes chat` (gemini-3.8-flash).
