# Competitor benchmark (2026-12-03)

How: YouTube Data API search by each joined campaign's creator name (last 30 days, most viewed, creator's own
channel skipped) = rival clippers in OUR campaigns. Gemini watched each public URL (trend_scout.watch). Frames
pulled at 0 / 0.7 / 1.5 / 3 / 6 / 10 s and scene cuts counted with ffmpeg (scene > 0.25).
Dulude campaign is paused (no rivals searched). Raw data: state/trends/2026-12-03.json ("rivals").
This now runs by itself every 3 days (trend_scout.py `competitors()`, GitHub trends.yml).

## Rival clips

| campaign | views | channel | length | cuts/10 s (measured) | frame 0 | headline | captions | sound |
|---|---|---|---|---|---|---|---|---|
| BOXABL | 32,258 | CARDZ_Z ([link](https://www.youtube.com/shorts/8x_3F2tTTcc)) | 14 s | 3.0 | footage + red arrow on the subject | "BRO GOT HUMBLED", black bar, white, all clip | small centre word, 1 word | beat + SFX on impacts |
| BOXABL | 29,570 | Card Central ([link](https://www.youtube.com/shorts/ZvcflCysb58)) | 13 s | ~3 (Gemini) | host close-up + title bar with emoji | skull-emoji title bar | cyan/white word-by-word | beat + SFX |
| BOXABL | 29,200 | Vancent ([link](https://www.youtube.com/shorts/2JxP3hfzXJ4)) | 20 s | 3.6 | Elon on red carpet + "CRAZYY!" | 2 lines on black: "A TINY HOUSE? 😱 / Why Would Elon Musk Pick THIS?" (yellow/red words) | big glow word, green key word | mystery doc music |
| Jason Wojo | 8,159 | Future Minds ([link](https://www.youtube.com/shorts/zg-clhoO3HQ)) | 28 s | 1.0 | speaker already talking | "THE 2 QUESTION HE ASK BEFORE HIRING SALES TEAM 🤔", black bar, red/yellow key words | yellow/white word | clean voice |
| Jason Wojo | 4,140 | Wesker ([link](https://www.youtube.com/shorts/z9KSmFFE9O4)) | 19 s | 1.5 | speaker + white bar | "THAT'S WHY RICH PEOPLE WEAR SIMPLE CLOTHES 💀" | small lowercase, green glow | clean voice |
| Jason Wojo | 3,760 | ORBIT ([link](https://www.youtube.com/shorts/3FEL6T9ojhc)) | 20 s | ~5 (Gemini) | guest mid-sentence + headline | permanent white-on-dark headline | yellow/white word | SFX on cuts |

Wider business/psychology podcast pages: not scanned this time (Gemini 503 overload); the 3-day scout covers niches.

## Ours (work/look_test, same Wojo moment, 18.7 s)

| look | cuts/10 s | frame 0 | headline | captions | sound |
|---|---|---|---|---|---|
| pop_banner | 2.1 | dark blue TEXT CARD, no face, until 1.6 s | 9 words in a rounded box over the top of the video | yellow word pop, green key | voice only |
| zoom_hook | 3.2 | tiny text on dark background (QC: "weak first frame") | none after 1.3 s | green word pop | voice only |

## Gaps, honest (biggest first)

1. **Frame 0 has no person.** Every rival opens on footage (a face, Elon, the house) with the headline already
   on. Ours opens on a 1.5 s dark text card. Viewers decide in that first second; a dark card reads as "ad/slide".
2. **Headline treatment.** Rivals: one solid black (or white) bar across the top, held the WHOLE clip, big
   condensed type, 2-3 key words in a second colour, often an emoji. Ours: a rounded floating box over the video
   (pop_banner) or no headline at all after 1.3 s (zoom_hook). Rival headlines are 3-9 words; ours (9) is at the
   long end but OK.
3. **Sound.** 4 of 6 rivals have a music bed and/or SFX on hits; ours is voice only. Not fixed yet: needs a
   licensed/royalty-free music source and per-campaign rules (Dulude allows music, others silent on it).
4. **Real visuals over generic cards.** Rivals cut to screenshots, real photos, B-roll from the same source, red
   arrows/circles on the subject. Ours uses glass "$3M" cards. Not fixed yet (needs face/subject tracking).

Not a gap: pacing. Measured cuts per 10 s: rivals 1.0-3.6, ours 2.1-3.2. Caption style is also close (word pop,
yellow/green key words). Length: rivals 13-28 s, ours 18-45 s: fine.

## What changed in the engine (owner approved 2026-12-03, in rotation at weight 1.5)

New look `headline_bar` in pipeline/hf_clip.LOOKS (fixes gaps 1 + 2):
- `face_first`: an opening kinetic_text card becomes speaker_full, so the speaker is on frame 0.
- `bar`: solid black 330 px headline bar for the whole clip, Anton 82 px, last 2 words + numbers in yellow;
  the video shifts down 200 px under it so the face is not covered (bottom stays black, like the rivals).
- In produce.py LOOK_DEFAULT (1.5); learn.py tunes it per campaign.
Sample: work/look_test/headline_bar.mp4, side-by-side: work/look_test/benchmark_side_by_side.jpg.
