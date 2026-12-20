# Main chat <-> reel chat link (topic in, finished reel out)

Reel chat = session `local_00e24373-3986-46b6-806a-8936957107fe` ("Daily reel workflow for reel-studio", folder ~/Desktop/reel-studio).
Main chat = this project (clipping-autopilot). Main never edits reel-quality work; it only sends briefs and collects results.

## Request (main -> reel)
1. Put the brief in `work/<topic>/reels/` (gitignored): `COMMON.md` (shared rules), `reelN/PROMPT.md`, `reelN/clip.mp4`, `reelN/words.json`.
2. Send ONE message to the reel session (SendMessage / send_message) with the folder path, "make reel 1 only, show the owner, wait", and the lessons file below.
3. Every brief MUST include `docs/reel_lessons.md` (copy it into COMMON.md). This is how the reel gets better each time.

## Result (reel -> main)
- Reel chat saves the finished file to `~/Desktop/reel-studio/outputs/<name>/` and tells the owner.
- When the owner approves, main copies the mp4 into `work/<topic>/done/` and queues it (draft_queue.json) only if the campaign switches are on.

## Improve loop (every conversation)
- Owner feedback on any reel -> one line in `docs/reel_lessons.md` (what was wrong, the rule) the same day, then send the new line to the reel chat.
- Lessons are rules, not stories. Keep each to 1-2 lines. Remove a lesson only when the owner reverses it.
