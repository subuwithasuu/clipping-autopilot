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

## Pipeline (status)
| Step | What | Status |
|---|---|---|
| 1 | Campaign intake, `campaigns/<name>/rules.yaml`, official source files | template ready |
| 2 | Transcribe + score 15–90s moments (Gemini) | not built |
| 3 | Cut + edit 9:16, hook-first (`docs/editing-spec.md`, `docs/style-guide.md`) | spec written, tools audited, not installed |
| 4 | Quality gate against rules.yaml | not built |
| 5 | Upload with spacing + daily caps | blocked on API approvals (see `docs/YOUR_TURN.md`) |
| 6 | `posted.csv` log per campaign | not built |
| 7 | Weekly learning report | not built |
| + | Live-stream clipping, creator VOD source finder | not built |

Order of work: (a) accounts and keys → (b) steps 2–4 tested on ONE sample video, 3 clips shown → (c) upload, log, learn.
