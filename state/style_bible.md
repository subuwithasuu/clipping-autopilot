# Style bible (auto)
163 reels with per-reel notes, 213 recipes, 1373 script lines read.

## Rules
- Use high-contrast multi-color palettes across at least 4 distinct hue families per reel, never blue-only; apply recipes like #2c3e50/#e74c3c/#ffffff/#3498db/#f1c40f/#27ae60, #1a1a1a/#ffcc00/#ffffff/#d92b2b/#2b5cd9/#2bd96
- Apply rapid kinetic motion using zoom punches (106+ instances), whip pans, and parallax layers with snappy exponential easing under 0.4 seconds per transition.
- Animate kinetic text with dynamic pop-ins, word-by-word scaling, or framed white rectangular banners matching primary speech beats.
- Structure every script for immediate retention: deliver a high-stakes hook in the first 2 seconds, follow a problem-proof-payoff framework, and force an absolute loop at the final frame.
- Keep script lines punchy and concise, averaging 3 to 7 words per line to maintain ultra-fast cognitive processing.
- Alternate cuts and visual actions on every beat or strict 1-second intervals to maximize viewer attention span and eliminate dead air.
- Synchronize heavy sound design elements—such as phonk bass drops, low-frequency drones, and sharp metallic hits—directly with impact frames and visual transitions.
- Pair clean voiceover tracks featuring light room reverb with high-energy sound effects (swords, thuds, paper slides) to anchor the motion graphics.
- Utilize centered pop-in words flashing on every beat or words that scale up individually as spoken to drive viewer reading speed.
- Maintain a relentless pacing rhythm using bounce, morph, and scale pop effects to keep the visual hierarchy chaotic yet intelligible.

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-C1KbBLx6u-4: #E8F0F2 #FF4B6C #FFFFFF #6C5CE7 #FDCB6E #00CEC9
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF

## Motion vocabulary
- (106) zoom punch
- (29) whip pan
- (27) hard cut
- (24) parallax
- (19) bounce
- (13) morph
- (11) text pop
- (10) wipe
- (8) scale pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp

## Technique catalogue
- **Zoom Punch**: Animate scale and translate using GSAP with transform-origin center on the target element. | timing: 0.3s to 0.5s, power2.out, 0s delay | use: To emphasize sudden impactful moments, punchlines, or key product reveals.
- **Whip Pan**: Rapidly shift x-percent or transform translateX across the viewport using a quick keyframed container shift. | timing: 0.4s, power2.inOut, 0s delay | use: To transition between scenes or connect two unrelated subjects dynamically.
- **Hard Cut**: Toggle visibility or display properties instantly without intermediate transition frames. | timing: 0.0s, linear, 0s delay | use: For rapid-fire pacing, beat-matching edits, or stark thematic shifts.
- **Parallax Slide**: Animate foreground and background wrapper elements at differing translation speeds using overlapping timelines. | timing: 0.8s to 1.5s, power2.out, 0.1s delay | use: To create depth and 3D space in flat 2D graphic layouts.
- **Bounce Pop**: Scale element from 0 to 1 with an overshoot easing curve applied to the transform property. | timing: 0.5s, back.out(1.7), 0.0s delay | use: To introduce UI badges, icons, or important callout bubbles playfully.
- **Morph Shape**: Tween SVG path data (d attribute) smoothly from one vector shape configuration to another. | timing: 0.6s, power2.inOut, 0s delay | use: To visually transform icons or illustrations into new symbols seamlessly.
- **Text Pop-In**: Animate opacity from 0 to 1 alongside a quick scale-up on individual word spans. | timing: 0.3s, back.out, 0.0s delay | use: To highlight dynamic kinetic typography synced to voiceover beats.
- **Wipe Transition**: Animate clip-path polygon or inset values across the container element to reveal content. | timing: 0.5s, power2.inOut, 0s delay | use: For clean screen transitions or progressive data reveals.
- **Speed Ramp Slow-Mo**: Animate playback rate or stagger timeline timeScale smoothly from fast motion down to linear slow. | timing: 1.2s, power1.inOut, 0s delay | use: To draw dramatic focus to a specific action or intricate visual detail.
- **Glow Pulse**: Loop an animation toggling filter drop-shadow and box-shadow intensity values on the target element. | timing: 0.8s, ease-out, 0s delay | use: To draw the viewer's eye to interactive elements, CTAs, or glowing highlights.
- **Isometric Pan**: Rotate and translate isometric graphic containers along specific coordinate axes using GSAP 3D transforms. | timing: 1.0s, power3.inOut, 0s delay | use: To showcase architectural layouts, dashboards, or multi-layered isometric product mocks.
- **Particle Flow**: Animate multiple small SVG circles or HTML dots along staggered random offset paths with fading opacity. | timing: 1.5s, linear, 0s delay | use: To add ambient background energy, magic trails, or celebratory confetti effects.
- **Typewriter Text**: Animate the width or character count of a clipping mask or inline text string incrementally. | timing: 1.2s, linear, 0.1s delay | use: To simulate live typing for code snippets, subtitles, or conversational intros.
- **Elastic Scale**: Scale element dimensions using an overshoot spring physics easing function on transform. | timing: 0.7s, elastic.out, 0.0s delay | use: To add bouncy, energetic personality to buttons, logos, or UI notifications.
