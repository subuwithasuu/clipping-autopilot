# Style bible (auto)
173 reels with per-reel notes, 223 recipes, 1410 script lines read.

## Rules
- Use high-contrast multi-color palettes across at least 4 distinct hue families per reel, never relying on a single color; use explicit recipes such as #2c3e50/#e74c3c/#ffffff/#3498db/#f1c40f/#27ae60, #1a1a1a/#ffcc00/#fff
- Apply rapid, high-impact motion vocabulary emphasizing zoom punches (115+ occurrences), whip pans, hard cuts, and parallax shifts to maintain continuous visual stimulation.
- Animate kinetic text with centered pop-in words, individual word scaling synchronous with spoken beats, or high-contrast rectangular banners featuring sharp drop shadows.
- Structure scripts around a strict hook-in-first-2-seconds formula followed by a problem, mechanism, or action, leading directly into an open loop and a definitive payoff.
- Keep script lines punchy and concise, averaging 3 to 8 words per line to allow instant readability under rapid cut conditions.
- Enforce a rapid cut rhythm ranging from 0.5 to 1.5 seconds per shot change, synchronized perfectly with beat drops or transition effects.
- Pair every visual transition and impact with heavy localized sound effects, including phonk bass drops, metallic hits, or sharp sword swishes layered over light background audio.
- Deliver voiceovers with high clarity, clean vocal tracks, light room reverb, and direct-address authority to command immediate attention.
- Integrate looping mechanics into the final frame of the script structure to drive algorithmic replay and engagement metrics.
- Avoid static or slow-moving compositions entirely; every frame must feature subtle scaling, parallax panning, or active particle flow.

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-BToLT3KyUEY: #8B4513 #FFD700 #FFFFFF #1E90FF #32CD32 #FF4500
- ref-C1KbBLx6u-4: #E8F0F2 #FF4B6C #FFFFFF #6C5CE7 #FDCB6E #00CEC9
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3

## Motion vocabulary
- (115) zoom punch
- (31) whip pan
- (29) hard cut
- (27) parallax
- (20) bounce
- (13) morph
- (12) text pop
- (10) wipe
- (8) scale pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp

## Technique catalogue
- **Zoom Punch**: Animate element scale from 1.3 to 1 using GSAP to create a sharp optical push-in punch. | timing: duration: 0.3s, easing: power2.out, delay: 0.0s | use: To emphasize a shocking statement or wake up viewer attention.
- **Whip Pan**: Translate element x from 100vw to 0 using GSAP with a fast duration to simulate a rapid camera pan. | timing: duration: 0.4s, easing: power2.inOut, delay: 0.0s | use: Transitioning rapidly between two contrasting visual points or subjects.
- **Hard Cut**: Toggle element visibility instantly in CSS/JS without transition interpolation. | timing: duration: 0.0s, easing: linear, delay: 0.0s | use: For rapid beat-synced cuts, data reveals, or abrupt scene changes.
- **Parallax**: Translate background and foreground elements at staggered distances relative to scroll or mouse position using GSAP. | timing: duration: 0.6s, easing: power2.out, delay: 0.1s | use: Adding spatial depth and dimensional immersion to flat UI or graphics.
- **Bounce**: Animate element y or scale using GSAP with an overshoot easing function to create a springy, elastic landing. | timing: duration: 0.5s, easing: back.out(1.7), delay: 0.0s | use: For playful, energetic UI notifications, badges, or callout bubbles.
- **Morph**: Transition SVG path d attributes smoothly using GSAP MorphSVG plugin. | timing: duration: 0.8s, easing: power3.inOut, delay: 0.2s | use: Transforming icons or shapes seamlessly into new symbols during narrative shifts.
- **Text Pop**: Scale text span from 0 to 1 with an overshoot easing using GSAP. | timing: duration: 0.3s, easing: back.out, delay: 0.0s | use: Highlighting specific power-words or kinetic captions on distinct audio beats.
- **Wipe**: Animate a CSS clip-path inset or width from 0% to 100% using GSAP. | timing: duration: 0.4s, easing: power1.inOut, delay: 0.0s | use: Revealing text lines, UI cards, or split screens cleanly from left to right.
- **Scale Pop**: Quickly scale element from 0.8 to 1.05 down to 1.0 with a snappy ease. | timing: duration: 0.25s, easing: power2.out, delay: 0.0s | use: Subtle emphasis on CTA buttons, stats, or key metric callouts.
- **Slide Up**: Translate element y from 50px to 0 with opacity fading from 0 to 1 using GSAP. | timing: duration: 0.5s, easing: power2.out, delay: 0.1s | use: Bringing in secondary paragraphs, bullet points, or footer titles smoothly.
- **Slow-Mo Ramp**: Interpolate timeline timeScale from fast to slow using GSAP tweening. | timing: duration: 1.2s, easing: power2.inOut, delay: 0.0s | use: Emphasizing dramatic reveals, intricate gestures, or peak visual moments.
- **Fade**: Animate CSS opacity from 0 to 1 using GSAP. | timing: duration: 0.4s, easing: linear, delay: 0.0s | use: Soft transitions between background plates or subtle ambient introductions.
- **Glow Pulse**: Animate CSS box-shadow blur and opacity on an infinite GSAP yoyo repeat cycle. | timing: duration: 1.0s, easing: power1.inOut, delay: 0.0s | use: Drawing continuous user attention to active buttons, warnings, or highlights.
- **Typewriter Text**: Animate text content length or character clipping mask reveal using GSAP steps. | timing: duration: 1.5s, easing: linear, delay: 0.0s | use: Simulating code generation, terminal output, or personal conversational dialogue.
