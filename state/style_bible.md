# Style bible (auto)
87 reels with per-reel notes, 106 recipes, 557 script lines read.

## Rules
- Use high-contrast multi-color palettes: palette 'Cyber Neon' (#0A0C14 bg, #00FFCC, #FF3366, #3B82F6), 'Retro Arcade' (#121212 bg, #FFD700, #00FFFF, #FF4500), or 'Vibrant Tech' (#111111 bg, #4285F4, #34A853, #EA4335). Nev
- Anchor every video with a fast 'zoom punch' (67% adoption) or 'whip pan' within the first 0.5 seconds to instantly capture attention.
- Keep script lines punchy and short (max 7 words per line) with the hook deployed in the first 2 seconds following a hook > problem > proof > payoff > loop structure.
- Animate kinetic text with sequential pop-ins, active keyword color changes, or sliding dark rounded rectangles with white sans-serif text.
- Apply rapid motion transitions: 18% parallax, 9% bounce, 8% morph, and 6% slow-mo ramps to maintain continuous visual engagement.
- Cut on a strict rhythm of 1.5 to 2.5 seconds per shot to match the aggregated 87-reel viral pacing standard.
- Layer a subtle low-frequency bass hum or atmospheric digital drone underneath crisp mechanical UI clicks and tech sfx.
- Deliver voiceovers at an accelerated, high-energy cadence with clean compression and zero dead air between lines.
- Open an immediate narrative loop in the script hook (e.g. an unsolved mystery, technical puzzle, or high-stakes question) and resolve it in the final payoff.
- Ensure all colorways incorporate a deep dark background (#000000 to #222538) paired with 3 to 5 saturated accent colors for maximum pop-culture contrast.

## Multi-colour palettes (most hue families first)
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-VMcyP5tyq_k: #E8D8B8 #FFC107 #FFFFFF #C0392B #2980B9 #34495E
- ref-fDSsXQXbiJNo: #0a0c14 #00ffcc #ffffff #ff3366 #3b82f6 #f59e0b
- ref-fDapqX6OP5f: #0D0D15 #00FFCC #FFFFFF #FF007F #9900FF #00FF66

## Motion vocabulary
- (67) zoom punch
- (22) whip pan
- (18) parallax
- (9) bounce
- (8) morph
- (6) slow-mo ramp
- (6) parallax scroll
- (5) wipe
- (5) hard cut
- (4) parallax pan
- (4) parallax slide
- (4) scale pop

## Technique catalogue
- **zoom punch**: Scale up an element from 0.8 to 1.0 using GSAP with transformOrigin center. | timing: 0.3s, power2.out, 0s | use: To emphasize key moments or new topics.
- **whip pan**: Animate translateX rapidly across the screen with severe motion blur filter. | timing: 0.4s, power2.inOut, 0.1s | use: To transition between distinct scenes rapidly.
- **parallax layer**: Move background and foreground elements at varying speeds using mouse or scroll offsets. | timing: 0.8s, power1.inOut, 0s | use: To add spatial depth to flat graphic compositions.
- **elastic scale pop**: Scale element from zero past its target size and settle using an overshoot back easing. | timing: 0.5s, back.out(1.7), 0.05s | use: To introduce playful UI cards or badge icons.
- **smooth morph**: Tween SVG path data dynamically from one geometric shape into another. | timing: 0.6s, power3.inOut, 0s | use: To seamlessly transform abstract icons into symbols.
- **speed ramp**: Accelerate playback or movement timing curve dynamically from slow motion to fast linear speed. | timing: 1.0s, expo.inOut, 0s | use: To build cinematic tension before a drop.
- **typewriter reveal**: Animate text container width or reveal character spans sequentially using a setInterval or timeline. | timing: 0.05s per char, linear, 0s | use: To deliver punchy dialogue or technical definitions.
- **slide up reveal**: Translate element vertically from 100% down to 0% inside an overflow-hidden wrapper. | timing: 0.4s, power2.out, 0.1s | use: To bring in titles and kinetic text lines cleanly.
- **highlight pill box**: Scale a rounded rectangle background div horizontally from width 0% behind target words. | timing: 0.3s, power2.inOut, 0.2s | use: To draw immediate focus to active keywords in sentences.
- **isometric pan**: Rotate container along X and Y axes while translating position across an isometric grid. | timing: 1.2s, power2.inOut, 0s | use: To showcase 3D product UI stacks or architectural layouts.
- **particle flow**: Generate HTML5 canvas or SVG dots moving along randomized bezier paths with variable opacity. | timing: 2.0s, linear, 0s | use: To create dynamic, high-energy background ambience.
- **hard cut wipe**: Instantly switch opacity or toggle CSS display classes between successive container frames. | timing: 0.0s, none, 0s | use: To match rapid beat drops in the background audio track.
