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
(the full prompt text is kept in this file below for the owner to paste)
