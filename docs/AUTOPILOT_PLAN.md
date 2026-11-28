# Clipping autopilot: full plan (2026-11-28)

Goal: find the best campaign, read its rules, pick the best moments from the source video, make clips with
strong motion graphics, test the hooks until they're strong, post, submit, measure, learn, repeat. The owner
only gets an email when a step legally or physically needs them.

Built the same way as the Pinterest autopilot: GitHub runs the steady jobs, the Mac does heavy video work and
anything that needs a browser, a tick timer plus health check keep it going, and state lives in the repo, so no
chat has to remember anything.

## 1. The loop

| # | Step | Where it runs | How | Owner needed? |
|---|---|---|---|---|
| 1 | **Scout campaigns** (daily) | Mac, Claude task | Read the public Discover page once a day, like a person would. Score each campaign (below). | No |
| 2 | **Join** the best one | Owner | Joining accepts the brand's terms, so you tap Join. You get one email with the top 3 and why. | **Yes, 1 tap** |
| 3 | **Read the rules** | Mac, Claude task | Copy the rules, files and source links into `campaigns/<name>/rules.yaml` (Gemini reads them into fields: tags, bio link, banned words, length, platforms, draft approval). | No |
| 4 | **Get the source** | Mac | yt-dlp, but only for the video the campaign gives. GitHub's servers are blocked by YouTube, so this runs on the Mac. | No |
| 5 | **Transcribe** | Mac (M5) | faster-whisper, word timings (already built). | No |
| 6 | **Pick moments** | Mac → Gemini | Already built: truth-checked hooks, sentence-aligned cuts. NEW: rank with what past clips taught us (`data/learnings.md`). | No |
| 7 | **Hook critic loop** (NEW) | Gemini | A second "viewer" pass scores each clip's first 2 s: does it stop the scroll, open a question, pay off before the end? It rewrites the hook and repeats, up to 3 rounds. Clips under the bar are dropped. | No |
| 8 | **Motion graphics** | Mac | Gemini plans the beats, then HyperFrames/Remotion render them: kinetic captions, counters, charts, callouts. Upgrades current `graphics.py`. | No |
| 9 | **Frame-by-frame QC** (NEW) | Mac → Gemini vision | Contact sheets every 0.5 s are checked for cut-off faces, overlapping text, typos, black frames and logos. Failing clips get re-edited (max 2 tries). | No |
| 10 | **Draft** (if the brand wants approval) | Mac, Claude task | Upload the draft in Content Rewards. | No* |
| 11 | **Post** | GitHub | IG + FB through the Meta API (built). YouTube: see decision B. Posts go out in the US evening (`config/posting.yaml`). | No |
| 12 | **Submit links** (≤30 min) | Mac, Claude task | Starts right after the post job finishes. | No* |
| 13 | **Measure** (NEW) | GitHub, daily | IG/FB insights via the Graph API, YouTube views via the YouTube Analytics API, plus Content Rewards earnings. Saved to `data/metrics.csv`. | No |
| 14 | **Learn** (NEW) | GitHub, weekly | Compare winners vs losers by hook style, first words, length, topic, graphics density and post time. Update `config/hooks.yaml` weights and `data/learnings.md`, which steps 6–8 read. | No |
| 15 | **Re-pick campaigns** | step 1 | The campaign score also uses our own views per clip in each campaign. | No |

\* Only if decision A is "yes".

### Campaign score (step 1)
Budget left × days left × rate per 1K × max payout per clip, with a penalty for many clippers per $ left,
TikTok-only rules (we can't post there from India), short submit windows, and "US viewers only" if our views come
from elsewhere. A bonus goes to our niche (business/money/mindset) and to campaigns where we already earn.
Skip it if under 15% of the budget is left or under 7 days remain (the platform closes at 90% used).

## 2. Keeping it running (same as Pinterest)
- **GitHub Actions**: post, measure, learn, health. `tick.yml` is triggered hourly by cron-job.org, since GitHub's
  own schedule skips runs, and a guard stops double runs.
- **Mac launchd helper** at login and every hour: downloads, renders, and kicks any overdue GitHub job.
- **Claude scheduled tasks** (fresh, small context each run, so the chat never fills up). All memory is in the
  repo: `state/queue.json`, `campaigns/*/posted.csv`, `data/metrics.csv`, `HANDOFF.md`.
  - `clip-scout` daily: steps 1 + 3
  - `clip-submit`: runs when a post job finishes, does steps 10 + 12
  - `clip-health` every 4 h: fixes code problems itself and emails shubhamkandpal63@gmail.com to itself only when
    you're needed (max one email per issue per day)
- **Gemini (free)** does all the thinking about content. Claude is used only for browser steps and fixes, to save
  Claude usage.

## 3. Things that stay with you (by rule or by law)
- Passwords, codes, CAPTCHAs, phone checks, "Allow" buttons, accepting terms, and joining a campaign.
- Making new accounts: I prepare the name, bio, logo and steps, and email you. Phone/SMS checks are yours.
- TikTok: not possible from India without a VPN, which we don't use.

## 4. "Train our own model": honest answer
With 3 clips there's nothing to train on. Fine-tuning qwen3:8b needs a few hundred clips with view counts.
Until then the system learns the way that works with small data: measured results go into `data/learnings.md`
and the hook weights, and every new clip is planned with them. At ~200 clips with metrics we can try a small
LoRA fine-tune on the Mac (MLX) as a hook scorer, and keep it only if it predicts views better than Gemini does.

## 5. Build order
1. Measure + learn loop, hook critic, frame QC, tick + health + email (no decisions needed).
2. HyperFrames motion-graphics upgrade, with 1 sample clip for your OK on the look.
3. Campaign scout + rules reader (needs decision A).
4. Auto submit drafts and links (needs decision A), YouTube auto-upload (needs decision B).
5. Mac helper + Claude tasks switched on, a 1-week watched run, then hands-off.

## 6. Decisions (owner, 2026-11-28)
- A = **yes**: Claude may use the owner's logged-in Chrome on Content Rewards (1 Discover read/day, drafts, link submits). Joining stays the owner's tap.
- B = **Mac helper Chrome** uploads YouTube Shorts (until then the daily Claude task uploads via YouTube Studio).
- C = **one clip per day**: task `clipping-post-approved` runs 05:00 IST daily (clip 2 on 29 Nov, clip 3 on 30 Nov).

## 7. Decision notes (as asked)
- **A. Content Rewards automation.** Your earlier rule was "no bots on Content Rewards". There's no official
  API (none found 2026-11-28). Full automation means a Claude task using your logged-in Chrome to read Discover
  once a day, upload drafts and submit links. Risk: their terms could treat that as automation and ban the account.
  Alternative: everything else is automatic and you get a phone email with the link to paste (about 1 min per clip).
- **B. YouTube upload.** (a) A Mac helper Chrome uploads in YouTube Studio, like the Pinterest video uploader;
  (b) apply for Google's API audit (free, takes weeks), then GitHub uploads; (c) you upload from the YouTube app.
- **C. Clips 2 and 3**: one per day, or both today.
