# Style bible (auto)
156 reels with per-reel notes, 206 recipes, 1349 script lines read.

## Rules
- Use high-contrast multi-color palettes: Recipe 1 (#111111, #F5A623, #FFFFFF, #E74C3C, #3498DB, #2ECC71), Recipe 2 (#2D1B4E, #FFD700, #FFFFFF, #FF0000, #00FFFF), Recipe 3 (#121216, #00E5FF, #FFFFFF, #FF1744, #FFEA00, #9C2
- Execute rapid motion vocabulary prioritizing 100x zoom punches, 29x whip pans, 25x hard cuts, and 23x parallax layers with snappy exponential easing under 0.4 seconds per transition.
- Format kinetic text as centered, high-impact pop-in words scaling up on each spoken beat with heavy black drop shadows or bold white outlines.
- Structure every script strictly around a hook > problem > proof > payoff > loop framework within a 5-step narrative arc.
- Keep individual script lines between 3 to 8 words maximum to maintain ultra-fast cognitive processing and high retention.
- Deliver the hook within the first 0 to 2 seconds utilizing shocking visual statements, provocative text overlays, or bold archival props.
- Cut rhythm must match audio beats tightly, averaging 1 to 2 cuts per second during hooks and accelerating during payoffs.
- Pair visual impacts with heavy synchronized sound design including phonk bass drops, metal sword clangs, and sharp impact thuds.
- Ensure voice delivery features a clean vocal track with crisp high-end EQ, light room reverb, and confident, fast-paced cadence.
- Design loops into the final frame by resolving the narrative payoff directly back into the hook's opening visual setup to maximize replay rate.

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-H6hyrQUXMkU: #121216 #00E5FF #FFFFFF #FF1744 #FFEA00 #9C27B0

## Motion vocabulary
- (100) zoom punch
- (29) whip pan
- (25) hard cut
- (23) parallax
- (17) bounce
- (13) morph
- (11) text pop
- (10) wipe
- (7) scale pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp

## Technique catalogue
- **Zoom Punch**: Animate the CSS transform scale from 1.3 down to 1 using GSAP with transformOrigin set to center. | timing: duration 0.3s, easing power2.out, delay 0s | use: To instantly grab user attention on a hook or main subject.
- **Whip Pan**: Translate the element horizontally using CSS transform X from 100% to 0% combined with a motion blur filter. | timing: duration 0.4s, easing power2.inOut, delay 0s | use: To transition quickly between two different scenes or subjects.
- **Hard Cut**: Instantly toggle CSS display or visibility properties without transition interpolation. | timing: duration 0.0s, easing linear, delay 0s | use: For rapid-fire pacing that matches high-energy beat drops.
- **Parallax Scroll**: Shift background and foreground SVG layers at different speeds using GSAP scroll or timeline movement. | timing: duration 1.2s, easing power1.inOut, delay 0.1s | use: To create a sense of depth and 3D space in flat motion graphics.
- **Bounce**: Animate element translation along the Y-axis using GSAP back.out easing for an elastic overshoot. | timing: duration 0.5s, easing back.out(1.7), delay 0s | use: To make UI elements, icons, or badges feel playful and tactile.
- **Morph**: Interpolate SVG path data attributes smoothly using GSAP MorphSVG plugin. | timing: duration 0.8s, easing power3.inOut, delay 0s | use: To seamlessly transform one brand logo or shape into another.
- **Text Pop**: Scale text from 0 to 1 with an overshoot using GSAP scale animation and heavy drop shadows. | timing: duration 0.35s, easing back.out, delay 0.05s | use: For kinetic typography that highlights key spoken words.
- **Wipe**: Animate a CSS clip-path polygon or inset property horizontally across the container. | timing: duration 0.6s, easing power2.out, delay 0s | use: To reveal new information, screens, or product features cleanly.
- **Scale Pop**: Quickly expand an element from 80% to 100% scale with a snappy ease. | timing: duration 0.25s, easing easeOutBack, delay 0s | use: To emphasize numerical stats, call-outs, or UI button clicks.
- **Slow-Mo Ramp**: Gradually decelerate the playback rate or animation timeline progress using an ease-out curve. | timing: duration 1.5s, easing power4.inOut, delay 0.2s | use: To highlight dramatic action sequences or emotional moments.
- **Slide Up**: Translate an element vertically from 50px below with an opacity fade from 0 to 1. | timing: duration 0.4s, easing power2.out, delay 0.1s | use: To introduce subtitles, bullet points, or footer elements smoothly.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity back and forth in a repeating GSAP timeline loop. | timing: duration 1.0s, easing easeInOutQuad, delay 0s | use: To draw focus toward interactive buttons or glowing cyberpunk accents.
- **Particle Flow**: Animate multiple small SVG circles or HTML dots along randomized paths using GSAP stagger. | timing: duration 2.0s, easing linear, delay 0s | use: To add atmospheric background movement and high-tech ambiance.
- **Typewriter Text**: Reveal text characters sequentially by animating CSS width or utilizing a character-split GSAP stagger. | timing: duration 1.2s, easing linear, delay 0.2s | use: To display code snippets, terminal logs, or narrative hooks.
