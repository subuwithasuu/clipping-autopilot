# clipping-autopilot

Paid clipping for **Content Rewards** (Whop) campaigns. Topic: business, money & entrepreneurship podcast/stream clips.
Separate from `pinterest-autopilot`.

## Hard rules
- Only clip content from campaigns the owner has joined. Never download random creators' videos.
- No bots or scrapers on Whop / Content Rewards. Browsing, joining and link submission happen in the browser with the
  owner, or through Whop's **official** API (`/bounty_submissions`) once it is set up.
- Never type passwords or keys. Keys live in `.env` (local) or GitHub Secrets, set by the owner.
- No fake views, no reposting the same clip twice to one account, no watermarks from other apps.
- Every third-party tool is read (README, licence, scripts) before it is installed. See `docs/tool-audit.md`.

## The loop

You pick a campaign. The rest runs by itself, reels go out without a question since 31 December 2026 (`ask_owner: false` in `config/autopilot.yaml`; `true` brings the approval mail back):

campaign list by mail → your pick → best unused moment (or a finished script for drawn characters) → story, headline, looks, music, effects →
checks → brand draft or post → views after 3, 12, 24 and 72 hours → the reason when views are low →
one better second version, and new weights for the next reels.

- The list comes once a week, and at once when you have joined a new campaign (the Mac helper reads its brief in the evening) or when the one you picked closes. It also names the best open campaigns to join, by what accepted clips earned there, what each is about and whether it fits the page that posts by itself. The site shows a campaign's rules only after you join, so those are checked then.
- A business campaign you join later goes to that page without asking. The link of every post is compared with what the campaign site really has once a day; a missing one shows up in the health check.
- Videos named in the brief are fetched one by one when the loop needs them. Nothing else is ever downloaded. A campaign without any video gets a cartoon scene: four finished jokes in `studio/skits.json` take five short phrases from its brief (`core/script_writer.py`). The free model fills them in, code checks each one, and the only claim about the product must stand in the brief.
- A campaign without a fitting page: you get one mail asking for it. Answer with the page's name.
- A reel whose campaign is closed or over waits, also after your yes: it would earn nothing, and some footage may only be used for its campaign.

```bash
./start_autopilot.sh --setup            # the first time: asks for everything once, then switches it on
./start_autopilot.sh                    # switches it on: goes on when the window closes, starts again with the Mac. Off: --stop
./start_autopilot.sh --status           # what runs, what is still switched off, what waits for you
./start_autopilot.sh --pick boxabl      # choose a campaign
./start_autopilot.sh --yes REEL         # your answer without a mail. No: --no REEL "why"
./start_autopilot.sh --posted REEL LINK # a reel went out by hand or through Antigravity
takeover                                # another AI goes on where Claude stopped (tool: ~/tools/relay)
./start_autopilot.sh --dry-run          # tests everything on copies: no mail, no post
```

**Once, by you:** `./start_autopilot.sh --setup`. It asks for the mail login (a Gmail app password, typed hidden, tried at Google first, kept only in `.env`), whether
approved reels may be posted (`posting:` in `config/autopilot.yaml`, it covers posts, brand drafts and links) and whether they also go to YouTube (`youtube_studio_upload:`). Then it switches
the loop on. Run it again to change an answer. Content Rewards asks for a login about once a month: `.venv/bin/python scripts/cr_helper.py --login` (your Gmail opens beside it, you type the
6 digits, the window closes itself).
After a change in `.env` run `./start_autopilot.sh` again: the loop reads it only when it starts. Its status page logs in to your mail and says if Google refuses the password.
Without the mail lines the loop still works, but its mails are only files in `data/outbox/`; the old GitHub alerts then tell you that reels wait.

| Step | File |
|---|---|
| Which campaign, which page | `core/campaigns.py`, `config/pipeline.yaml` |
| What goes viral in the niche | `core/research.py` reads the weekly study of `scripts/format_finder.py` |
| Moment, story, headline | `core/story_architect.py`, `studio/STORY_RULES.md` |
| Scripts for drawn characters | `core/script_writer.py`, `studio/skits.json`, `studio/topics.json` |
| Build | `core/clip_miner.py` and the reel engine (path in `config/pipeline.yaml`, described in its `engine/SPEC.md`) |
| Your yes or no | `core/approval.py`, `core/mailer.py` |
| Post | `core/publisher.py`, then the older `scripts/post_next.py --mac` (official APIs), `scripts/youtube_backfill.py` and `scripts/cr_helper.py` (brand drafts, and the link right after the post) |
| Pages without an API | Antigravity takes your approved reels from `data/to_post.md` and posts them before its own. Nothing posted within a day: you get the video and caption by mail and answer with the link. The loop hands the links in |
| Why views are low, and the fix | `core/analyst_loop.py`. Posts, verdicts and views of all your pages come from the campaign site (`scripts/cr_helper.py look`, private in `data/cr_posts.json`) |
| Logins still good | `core/auth_vault.py` (looks only, never signs in) |
| Runs it all | `supervisor.py`, log in `logs/clipping.log`, reports of broken steps in `data/incidents/` |

By hand: `python core/clip_miner.py --campaign boxabl`, `python core/analyst_loop.py`. Use the Python named in `config/pipeline.yaml`.

`data/` is private and stays on this Mac. `state/` and `campaigns/` are pushed to the public repo by the Mac helper.
