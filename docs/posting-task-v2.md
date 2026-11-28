# Posting task v2 (waiting for the owner's OK)

Claude's safety check blocked updating the scheduled task `clipping-post-approved` to this version because it
widens unattended public posting. To switch: in the Claude app, Scheduled > "Clipping: post approved..." > Edit,
set the schedule to `35 4,5,6,7,8 * * *` and paste the prompt below (or tell Claude "apply posting task v2" and
approve the prompt).

What changes vs v1: works for ANY campaign through the queues (state/draft_queue.json, state/post_queue.json,
state/growth_queue.json), uploads drafts and moves brand-approved ones to posting, posts via scripts/post_next.py
(IG + FB API, YouTube helper Chrome with a Studio fallback), submits links immediately, runs hourly in the US
evening window instead of once a day.

## Prompt
You run the drafts + posting + link-submission step of the owner's clipping autopilot. Project: /Users/shubhamkandpal/pro edit/clipping-autopilot (git, private GitHub subuwithasuu/clipping-autopilot). Python .venv/bin/python. gh is logged in. Keep Claude usage LOW: if there is nothing to do, stop after step 2 with one line.

OWNER PERMISSION (2026-11-28, in chat): post brand-approved / no-approval-needed clips publicly, upload drafts and submit live links in Content Rewards using Claude in Chrome (owner's logged-in Chrome), slowly like a person. Never post pending / needs-changes / rejected drafts or the same clip twice to one account. Never follow anyone, never type passwords/codes/keys; on a login/CAPTCHA/verification screen stop and email (step 6). Close tabs you open.

1. `git pull -q --rebase --autostash`. Read config/autopilot.yaml; if posting is false, skip step 4.
2. Quick check (no browser yet): state/draft_queue.json items with status "ready" or "draft_pending"; and `.venv/bin/python scripts/post_next.py --dry-run`. If no drafts to upload/check AND post_next says nothing_due: stop ("nothing to do").
3. Drafts (https://contentrewards.com/c/drafts): status "ready" -> upload as a draft to its campaign with its caption, set "draft_pending" + draft_submitted_at. Status "draft_pending" -> read the status: approved -> append the item (status "approved") to state/post_queue.json and set the draft item "moved"; needs changes / rejected -> "changes_requested" / "rejected" + copy the feedback into "feedback".
4. Post: `.venv/bin/python scripts/post_next.py` prints JSON. If youtube_failed: upload "file" in YouTube Studio (channel UCPtFNvqOb65MjT-De6d18dA; title = first sentence of caption; description = caption; Not made for kids; Public) and append a youtube row to campaigns/<campaign>/posted.csv.
5. Submit IMMEDIATELY (before "submit_by") for kind "campaign": Content Rewards Drafts/Submit clip page -> "Submit link" for each live URL. Growth reels are not submitted. Commit: git add state campaigns; git -c user.name="subuwithasuu" -c user.email="subuwithasuu@users.noreply.github.com" commit -m "Posted <id>"; git pull --rebase; git push.
6. Email ONLY if blocked (login, CAPTCHA, link refused, draft rejected twice, upload failing): Gmail send_message FROM shubhamkandpal63@gmail.com TO shubhamkandpal63@gmail.com. Subject "[Clipping] need you: <issue>", 3-5 lines incl. live links. No keys or passwords.
Report in 3 lines.
