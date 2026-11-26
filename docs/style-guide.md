# Style guide: "documentary polish" techniques

Source: a motion-design tutorial (After Effects, documentary-style explainer) that the owner shared on 2026-11-26.
Summarised here in our own words as techniques, not copied. Applies to the owner's **long videos and Reels/Shorts**.
Campaign `rules.yaml` → `banned_styles` always wins: many campaigns want the creator's footage clean, so the heavier
effects are off by default for campaign clips.

## What the tutorial does well (the lessons)
1. **It opens on the finished payoff.** The narration hook ("this wasn't science fiction, it was a real proposal")
   plays over the best visuals first; the explanation comes after. Same idea as our `cold_open` / `bold_line`.
2. **Depth instead of flat frames.** Separate the image into layers (background, subject, text) at different distances
   and move a camera through them: parallax.
3. **Eased, never-stopping camera moves.** Fast start, slow drift, never a dead stop (continuous easing). A move that
   ends a scene speeds up into a hard cut; the next scene starts fast and slows down, so motion carries over the cut.
4. **Match cuts on shape.** A round moon becomes the round object in the next scene at the cut: the eye follows the
   shape, so the cut feels seamless.
5. **Impact = shake + flash.** On the hit beat: a ~0.5s screen shake, a 3-frame directional blur, a 5-frame warm
   colour flash.
6. **Text that earns attention.** Big headline words, a light sweep / shine across them, masked reveal from below
   with blur.
7. **Finishing layer.** Colour grade (lift shadows a little, gentle contrast, saturated but natural skin), subtle
   glow on light sources, film/grain texture in overlay mode, soft edge blur/vignette, slight lens distortion,
   a faint brightness flicker, and a 3-frame blur on every cut.
8. **Sync to the voice.** Every move and effect is timed to the narration audio.

## How we automate it (no After Effects needed)
| Technique | Shorts / campaign clips | Long videos | How (ffmpeg / PeakCut / HyperFrames) |
|---|---|---|---|
| Payoff-first opening | **yes** (hook styles) | yes, cold open before the title | cut list from `docs/editing-spec.md` |
| Punch-in on key words, eased | **yes** | yes | `zoompan` / crop with ease curve, timed to word timestamps |
| Speed into a cut, slow out of it | yes, on jump cuts | yes | eased zoom ramp ending at the cut, reverse ramp after |
| Impact shake + flash | on the peak only, max 1 per clip | on big beats | crop jitter (decaying), `gblur` 3 frames, colour flash overlay |
| 3-frame blur on cuts | yes (subtle) | yes | `gblur` ramp around each cut |
| Text hook with shine | **yes** (hook overlay) | chapter titles | PeakCut caption styles / HyperFrames overlay render |
| Colour grade | light only (creator's look) | yes | `eq` + a LUT (`lut3d`), per-campaign off switch |
| Grain/texture overlay | off by default | yes | only CC0 or self-made textures, licence logged |
| Vignette / edge blur | light | yes | `vignette`, masked `gblur` |
| Parallax from layers | no (live footage) | **yes**, for still images/B-roll | HyperFrames/Remotion 3D layers; needs owner's own layered art |
| Match cut on shape | rarely | yes, planned per video | manual pick; automation suggests candidates only |

## Defaults
- Campaign clips: `grade: light`, `texture: off`, `shake: peak_only`, `cut_blur: subtle`. Overridden by rules.yaml.
- Owner's own long videos and Reels: all on, at tasteful levels. A sample is shown before the defaults are locked in.

## Assets rule
Textures, whoosh/impact sounds and LUTs must be self-made or CC0 / clearly licensed, logged per clip like music.
Paid plugins mentioned in the tutorial (Looks, Deep Glow) aren't needed; free equivalents above.
