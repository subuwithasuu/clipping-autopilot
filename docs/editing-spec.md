# Hook-first editing spec (applies to every clip)

Goal: seconds 0–3 stop the scroll, the clip flows straight into the content, and the end pays off the hook.
Settings live in `config/hooks.yaml`. Campaign `rules.yaml` always wins (length, banned styles, required text).

## 1. Find the hook inside the clip
- Score every sentence in the clip window: punchline, shocking line, big number, strong opinion, laugh, reaction.
  Inputs: transcript (Gemini), loudness/pace spikes, chat spikes, viewer-clip overlap.
- The hook must come from **this** clip and be paid off **in** it. Gemini also returns `payoff_at` (timestamp).
  No payoff found means it's not a hook, so pick the next one. No invented claims, numbers or quotes.

## 2. Opening styles (one per clip)
| id | Style | Edit |
|---|---|---|
| `cold_open` | Cold open | peak moment 1–3s → 0.2s transition (whoosh / white flash / zoom) → jump to setup |
| `bold_line` | Bold line first | start exactly on the strongest sentence; cut every word before it |
| `open_loop` | Question / open loop | text overlay poses the question; the answer lands in the last seconds |
| `reaction_first` | Reaction first | the face reacting (needs a visible face: face tracking) → then the thing reacted to |

Choice rules: `reaction_first` only if a face with a clear reaction is found; `cold_open` only if the peak is ≥8s after
the start (otherwise use `bold_line`); `open_loop` only if the payoff is in the final 30%.

## 3. Text hook overlay (first 2s)
- 5–10 words, big, high contrast, top-centre safe area (below 12% from top, clear of platform UI on the right).
- Must match what's said. Gemini writes 3 options and a second check scores them for truthfulness against the
  transcript; any option that overstates the clip is dropped. Keep the best, log all 3.

## 4. After the hook
- Remove dead air (>0.35s silence) and fillers ("um", "uh", "like", "you know", repeated starts).
- Jump cut every 2–4s **or** a punch-in zoom (100% → 110–115%, eased) on key words. Never both on the same beat.
- Word-by-word captions with key words highlighted (numbers, money, names, strong verbs).

## 5. Ending
- Cut right after the payoff, with no fade. If the last line connects back to the hook, end on it so the loop replays cleanly.

## 6. A/B test
- Top-ranked moments get 2 versions with different hook styles. `posted.csv` logs `hook_style` and `hook_text`.
- Weekly report ranks hook styles by average views and 3-second retention (YouTube Analytics); winners get more weight
  in `config/hooks.yaml` (`style_weights`).
- A/B versions go to **different platforms or accounts**, never the same clip twice to one account.

## 7. Quality check (any "no" sends the clip back for a re-edit, max 2 tries, then a logged fail)
1. Does the first second make sense with the sound off (overlay or caption on screen at 0.0s)?
2. Is the hook paid off (`payoff_at` inside the clip)?
3. Within the campaign's length and rules?
4. Captions match the audio (word error check against the transcript)?
5. No other-app watermark, no misleading edit?

## First test
3 sample clips from the owner's sample video, each a different hook style, shown before this runs on everything.
