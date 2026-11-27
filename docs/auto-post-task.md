# Scheduled task: post approved clips (ACTIVE since 2026-11-27, Auto mode)

Creating this scheduled task was blocked by Claude Code's permission check (2026-11-27), because it would publish
to public accounts unattended. To turn it on, allow `mcp__scheduled-tasks__create_scheduled_task` (approve the
prompt when asked, or add a permission rule), then ask Claude to "create the clipping auto-post task from
docs/auto-post-task.md".

- **Schedule:** cron `0 5,7 * * *` (05:00 and 07:00 IST = 6:30 and 8:30 pm New York). Runs only while the Claude app is open
  and the Mac is awake.
- **Task id:** `clipping-post-approved`

## Prompt
You run the posting step of the user's clipping project in ~/pro edit/clipping-autopilot (git repo, private GitHub
subuwithasuu/clipping-autopilot). Use the Claude in Chrome tools in the user's Chrome, where they are already
logged in.

STANDING PERMISSION (user, 2026-11-27): post a clip publicly ONLY if its draft is APPROVED by the brand in Content
Rewards. Never post pending, needs-changes or rejected drafts. Never post the same clip twice to one account. Never
follow any account. Never use a VPN. Never type passwords, codes or keys; on any login, CAPTCHA, code or Allow
screen, stop and report.

Read first: config/posting.yaml, campaigns/jason-wojo/rules.yaml, campaigns/jason-wojo/drafts.csv,
campaigns/jason-wojo/posted.csv.

1. Open https://contentrewards.com/c/drafts; read each draft's status; match to drafts.csv rows.
2. Needs changes / Rejected: don't post; copy the feedback into drafts.csv and report.
3. For each APPROVED draft not in posted.csv, post ONE clip per run (≥90 min apart per account, max 3/day) using
   clips/draft_upload/wojo_clip_N.mp4 and the exact caption from drafts.csv:
   - Instagram Reel as @scalemindsetdaily.
   - Facebook Reel as the Page "Scale Mindset Daily" (facebook.com/reels/create; composer must say Scale Mindset
     Daily; Public; Boost off).
   - YouTube Short via YouTube Studio on channel UCPtFNvqOb65MjT-De6d18dA; title = first sentence of caption;
     description = caption; not made for kids; Public.
4. Submit each live URL in Content Rewards and append to posted.csv.
5. Commit + push. Close opened tabs. Report in 3–5 lines.
If nothing is approved, report draft counts and stop.
