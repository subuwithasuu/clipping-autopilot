# For ANY AI agent working on this repo (Claude Code, Hermes Agent, Codex, Gemini CLI, ...)

## Start here
- `data/page_orders.md` says which page rests and which one tries a new format. The view doctor (`addons/growth_iterator.py`) writes it from real views every hour. STOP means: post nothing there, delete nothing. It beats every older posting plan.
- The owner says "continue", "go on" or "take over": read `work/ANTIGRAVITY_RESUME_PROMPT.md` (always fresh, the loop writes it) and do its first open step.
- More about what Claude did, or a job outside this folder: run `python3 ~/tools/relay/takeover.py brief`. It prints the task, the plan, the next step and what other AIs did since. Before you stop: `python3 ~/tools/relay/takeover.py note "YOUR NAME: done | next"`.
- Antigravity posts on the owner's pages without an API, on the owner's order. Before every slot open `data/to_post.md`: a reel listed there for your page goes out instead of one of your own, then run the command written under it. One poster per page: 2 reels a day per page, 12 hours apart, your own and listed ones together.
- Owner's decision, 31 Dec 2026 (typed in chat): reels go out WITHOUT asking the owner, up to 3 a day per account, in every joined campaign (`ask_owner: false` in config/autopilot.yaml). So the check before posting is the only gate. A film may only get the status `ready` or `approved` when somebody has looked at it: the headline is true for the picture, the text covers no card and no app window, no foreign subtitles, the sound is at about -14 LUFS, the same film never ran on that platform. Films with the status `look` in state/post_queue.json failed that check or have not had it: never set them to `ready` in bulk. Brands that want drafts first still get the draft first.
- Owner's permission, 31 Dec 2026 (typed in chat, after the list of steps): an agent may click through Google's consent pages for the owner's own 14 YouTube channels and publish the owner's own Google app (`scripts/youtube_sign_in.py`, done on 1 Jan 2027). Passwords, codes, passkeys, CAPTCHAs and "Verify it's you" stay with the owner.
- One film goes to one page once. Every try is written down before the post (`trying` in `state/post_queue.json`, `scripts/post_next.py`), because a page that reports an error may have posted anyway: on 31 Dec one reel went out five times on Instagram that way.
- A brand asks for statistics in the Content Rewards chat: the loop records them and answers by itself within the hour (`addons/submission_manager.py`, `addons/stats.py`, owner's order of 27 Dec 2026). Do not answer the same request a second time. Any other message to a brand needs the owner's yes.
- `supervisor.py` runs all the time. It loads repaired code by itself two minutes after the last edit, if that code can be loaded. Never start a second one.

Read HANDOFF.md first (status, decisions, account IDs) and docs/MISTAKES.md (past mistakes: never repeat them); full history of old sessions is indexed in docs/PAST_SESSIONS.md (search it, never read whole), then docs/AUTOPILOT_PLAN.md and docs/YOUR_TURN.md.
The owner switches between agents when one runs out of usage, so ALWAYS leave the repo the way you'd want to find
it: update HANDOFF.md (short, dated) and commit + push before you stop.

Hard rules (owner's, never break them):
- Never type, print, store or commit passwords, codes, API keys or tokens. Keys live in GitHub Secrets / .env and
  are pasted by the owner (scripts/owner_setup.zsh). Stop at logins, CAPTCHAs, "Allow" screens and payments.
- Never spend money or start paid plans/trials without the owner's OK.
- Never post publicly or submit to Content Rewards outside the existing scripts (post_next.py, cr_helper.py) and
  the switches in config/autopilot.yaml. Never follow accounts, never use a VPN or fake location.
- No scraping/bots beyond what the owner approved (Content Rewards via cr_helper.py, slowly). Official APIs only.
  Owner-approved exception (2026-12-04): recurring READ-ONLY Instagram trend viewing from the owner's Mac via scripts/ig_trends.py: weekly,
  any time the Mac is on (owner widened 2026-12-18, typed in chat; was 17:00-04:00 IST), >= 3 s between actions (it waits 8-15 s), never follow/like/save/comment/post, stop on any 429 and back off 24 h.
  Owner-approved exception (2026-12-05): the cloud may download YouTube SOURCE videos (never post, never log in to any account) through the owner's
  IPRoyal residential proxy, as the PRIMARY route since the owner's widening on 2026-12-05 (typed in chat; config youtube_proxy_primary), only the needed clip range (--download-sections), secret IPROYAL_PROXY set by the owner,
  hard budget 2.3 GB total (stop at 90%, state/proxy_budget.json, needs-you issue). No reactivation, auto top-up or purchase of the plan.
  Owner-approved exception (2026-12-05, typed in chat): the Content Rewards login session (cookies for contentrewards.com only, mode 600) may live on the Oracle ARM
  server (ubuntu@137.23.40.119) for Content Rewards browser steps (Drafts read-only checks, draft upload, link submit). Never copied elsewhere, never committed or printed.
  Owner-approved exception (2026-12-05, typed in chat): scripts/youtube_backfill.py may upload the owner's posted clips to YouTube Studio (channel scalemindsetdaily) from the Oracle ARM server
  using exported Studio cookies (Google + YouTube cookies only, from the owner's real Chrome via scripts/export_yt_session.py, ARM file ~/yt_state.json mode 600, never printed/committed), inside 16:30-04:30 IST, max 3 per day. Config youtube_studio_upload.
  Owner-approved exception (2026-12-05, typed in chat): the ARM route for YouTube upload failed (Google 'Verify that it's you' on the datacenter IP), so scripts/youtube_backfill.py may instead run on the owner's Mac (residential IP)
  with the same Studio cookies exported from the owner's real Chrome (Google + YouTube cookies only, ~/Library/Application Support/ClippingAutopilot/yt_state.json mode 600, never printed/committed), same limits: inside 16:30-04:30 IST, max 3 per day. The ARM no longer uploads.
  Owner-approved exception (2026-12-06, typed in chat): scripts/youtube_backfill.py may upload the owner's posted clips to YouTube Studio on the owner's Mac through a dedicated profile of the owner's real Google Chrome
  (~/.cliphelper-chrome, logged in by the owner himself once), driven locally over a debugging port (127.0.0.1:9226), inside 16:30-04:30 IST, max 3 per day. No cookies copied anywhere; Google's 'Verify it's you' is never automated.
- Chrome profiles of the helpers (`chrome-cr`, `chrome-ig`, `chrome-youtube`): never start them with Playwright's default `--use-mock-keychain`, it wipes the logins a normal Chrome saved there, and the other way round. Copy the launch line of scripts/cr_helper.py `_browser`. Close the profile when you are done: only one program can have it open. For `chrome-cr` take the lock first (`my_turn` in cr_helper.py).
- Who owns a queue entry: `"mac": true` with a status `mac_...` belongs to the loop on this Mac, everything else to the server (`scripts/arm_cr.sh`). Neither touches the other's.
- State files are written by the Mac, the server and GitHub: pull only with `bash scripts/pull.sh`.
- A health problem that only one machine can see needs `seen-by` in its alert (see `loop_issues` in scripts/health.py), or the other machine closes it again.
- Content Rewards pages: keep the data a page loads for itself (`site_read`, `joined_now`, `drafts_on` in cr_helper.py), never call its API directly and do not click through cards. A link counts as submitted only when the site's own list has it (`arrived`), never because of words in a window. The owner's posts, drafts and debug pictures stay in `data/`; `state/` is public.
- Audit any GitHub tool (README, licence, scripts) before installing: scripts/tool_scout.py.
- Talk to the owner in short, plain English; batch their steps; don't drop the plan when they ask a question.

How it runs (no AI needed day to day): GitHub Actions (views, learning, trends, research, health, comment replies,
hourly tick via cron-job.org) + Mac helper (scripts/mac_helper.py: produce, post, submit, drafts, discover, alerts)
+ Gemini (own free key) with Ollama qwen3:8b as fallback. Problems that need the owner open a GitHub issue labelled
`needs-you`. An AI agent is only needed to IMPROVE or FIX the system: start from open `needs-you` issues,
state/health.json, docs/engine-wishlist.md and the "Open follow-ups" in HANDOFF.md.

Test before you push: `.venv/bin/python scripts/health.py --local`, `scripts/post_next.py --dry-run`,
`scripts/produce.py --dry-run`, and every file in `tests/`: `tests/run_all.sh` runs them all at once (push only when it ends with `, 0 failed`). Python: .venv/bin/python. gh CLI is logged in.

## Making a clipping reel (since 31 Dec 2026)
One small order file makes one reel: `campaigns/<campaign>/reels/ID.yaml`. Form and examples: the text at the top of `scripts/recipe_reel.py`. What wins right now in each campaign: `state/format_study.json` and `state/account_study.md` (new every day). Use the Python named in `config/pipeline.yaml`.
- Boxabl and every campaign joined later: the cloud does it alone (`scripts/recipe_director.py`, `.github/workflows/recipe-reels.yml`). Once a day `tick.yml` starts it for the campaign whose reels run out first. `cloud: false` in `config/format_study.yaml` = made by hand on the Mac. The strict look: Google's two good free models first, then `scripts/second_look.py` (a free model of another company, twelve pictures and the spoken words; `second-look.yml` tries a viewer on known reels). One account per company: no second Google accounts to get around a limit, those accounts hold the channels.
- Pokémon auctions: on the Mac, because the brand's clips are private (`campaigns/pokemon-clipping/source/`, never in git).
  1. `python scripts/price_read.py pokemon-clipping fresh3/1 fresh3/2` reads card, app price, every bid and the hammer into `prices.yaml`. Look at each clip once.
  2. Write the idea into `price_reels.yaml` (which cards, which cuts, headline). `python scripts/price_orders.py pokemon-clipping ID` makes the order. No number is typed by hand.
  3. `python scripts/recipe_reel.py campaigns/pokemon-clipping/reels/ID.yaml` builds the film. It stops when a swear word would be heard.
- Parrot, Psyopanime, any brand with long 16:9 films: `campaigns/<campaign>/clips.yaml`, one line per clip (film, seconds, headline). `python scripts/sub_clips.py campaigns/<campaign>/clips.yaml` writes the orders: picture cut to the face of every scene, old subtitles and logos left out, words big and in time. Add `--look OUT` first and look at the cuts. Where the cuts and faces come from: `scenes.json` in the folder named under `work:`.
- Look before it goes out. The very first picture shows the card or the house, not a card back, a banner or a price table. The headline is true for every card in the film ("double" means at least twice). No music from the seller's room, no rude chat line, text covers no card and no app window, about -14 LUFS.
- Look at every film: `scripts/look_reels.sh OUT ID ID ...` makes one picture of up to 14 films and measures the loudness. Wrong: an empty square instead of an emoji, a cut-off face, a card back or banner as the first picture, a claim the brand never made.
- Then `python scripts/line_up.py ID ID ...`: uploads the films, puts them into the line and checks that each one is complete on GitHub. The order of the line is the order of posting; any free channel of the campaign takes the next one. Drafts-first brands: the reel goes to the brand by itself. Commit and push `state/post_queue.json` with `bash scripts/push.sh`.

## The owner joins a campaign, the rest happens by itself (since 1 Jan 2027)
1. Every hour the server looks at the joined campaigns (`cr_helper.py rules`). A new one: the brand's own facts go to `state/new_campaigns/<id>.json`.
2. The next `tick.yml` starts `.github/workflows/new-campaign.yml` (`scripts/new_campaign.py`): `rules.yaml`, an entry in `config/format_study.yaml`, two free YouTube channels and two free Instagram pages (`campaigns: []` in `config/channels.yaml`), one mail to the owner that says what runs and what only they can do. Gambling and adult campaigns are not started.
3. The next tick makes its first reels. The films come from the brand's own public link (Drive, Dropbox), never from YouTube: GitHub may not load there.
4. The server posts them, or sends them to the brand first and posts after its yes, and hands in the links.
Instagram: nine pages have a posting key since 1 Jan 2027 (`secrets/ig_tokens.json`, keys that do not end, made with `scripts/ig_connect.py` and Meta's "Unified login"). A new page: invite it as Instagram Tester of the owner's app, accept in the page's own window, open the login link, Save, then hand the key file to the server.
Content Rewards lets the sign-in of a connected page expire ("Sign in again" in its settings). It then takes no link of that page, although its form closes as usual. The server reads that list every hour into `state/cr_sign_in.json`, posts nothing on these pages and mails the owner. Renewing: `scripts/cr_sign_in_again.py` on the Mac, the owner types the page's password. The true page of every window: `instagram <page>` in `config/pipeline.yaml`.
A page or channel that is refused keeps its reels (`state/ig_fails.json`, `state/yt_fails.json`), the owner gets a mail after three refusals.
A brand that is silent: `scripts/brand_reminder.py` (server) writes after 2 days, again every 4 days, three times at most. A brand that asks for numbers: `scripts/brand_stats.py` (server, every two hours) answers with views and likes; countries and age only from the Mac (`addons/stats.py`), the owner gets a mail. Both machines note answers in `state/brand_stats.json`, never the brand's words. A brand that wants the recordings in its own Whop chat has `campaign: stats_chat` in its rules.yaml (Pokemon: clipperazzi): the Mac sends them there (`addons/whop_chat.py`, the owner is signed in to Whop in the clip helper's Chrome, port 9226) and leaves a short word on Content Rewards; `state/brand_recordings.json` says which page's recording is there, and the server points to it while the Mac is closed.
All daily jobs start from `tick.yml` (an outside timer calls it every hour). GitHub's own timers are often skipped, so nothing important may depend on them.

## Self-heal rule (owner, 2026-12-10)
Any failure class must be fixed at the root AND guarded in the same pass (independent watchdog outside GitHub Actions, one deduped mail per 12 h). On a failed run with no logs, read the check-run annotations first (billing/limits). The repo is public so Actions minutes are free; never make it private again without a replacement.

## Owner exception: Instagram reference-reel downloads (2026-12-10)
Owner approved in chat (dialog answer "Yes, approve"): download PUBLIC Instagram reels the owner lists in state/ref_reels.txt, no login, no cookies, read-only, from the Mac's own connection, 480p, first 75 s. Config ref_instagram_fetch: true. Third-party reel files are never committed (repo is public); only paraphrased notes/recipes are. Reels that need a login are skipped, not worked around.

## Owner exception: Edge TTS for the growth voice (2026-12-10)
Owner typed in chat: use Edge TTS (en-US-AndrewMultilingualNeural) for the GROWTH account voice only, as a fallback until a human voice is found. Unofficial Microsoft endpoint via the `edge-tts` package; never for campaign clips (those keep the campaign's original audio). Config growth.yaml voice.engine; falls back to Kokoro on failure.

## Audio policy (owner, 2026-12-18, typed in chat)
1. Podcast/clipping clips: ONLY the source's own voice (campaign original audio); never our TTS voice. SFX/bed may sit under it (pipeline/sound.py, only where campaign rules allow music).
2. No source voice (faceless growth reels): our chosen voice (Chatterbox neutral, config growth.yaml voice.engine), with whooshes on layout changes, pops on numbers, bed ducked under the voice (sound.mix_growth).
3. Long-form YouTube documentary: narrated with the chosen voice; NOT BUILT yet (Chatterbox is ~40x real time on the Mac: use Kyutai or a split render for long scripts).

## Reel chat link
Briefs to the reel chat and its results follow `docs/reel_link.md`. Every owner comment on a reel becomes a rule line in `docs/reel_lessons.md` the same day and is sent to the reel chat with the next brief.
