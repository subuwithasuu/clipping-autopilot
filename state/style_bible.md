# Style bible (auto)
134 reels with per-reel notes, 184 recipes, 1280 script lines read.

## Rules
- Use multi-colour palettes, never blue-only: #2c3e50/#e74c3c/#f1c40f, #1A162B/#F39C12/#E74C3C, #111111/#4285F4/#EA4335
- Use zoom punch, whip pan, bounce; 0.3-0.6s; ease-out-back easing
- Words scale up on pop, black stroke, white fill, instant fade-in
- Hook in first 2 seconds, open loop, payoff at end
- Keep script lines under 12 words each
- Cut every 0.8-1.2s, hard cuts, no slow fades
- Layer upbeat track, pop SFX per word, subtle background hum
- Voice: energetic, crisp, 150-170 wpm, no breathy pauses
- No human faces, use abstract shapes and product close-ups only
- End with open loop, seamless cut back to hook start

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-0KdXL8zvEHM: #1A162B #F39C12 #FFFFFF #E74C3C #2ECC71 #34495E
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-H6hyrQUXMkU: #121216 #00E5FF #FFFFFF #FF1744 #FFEA00 #9C27B0

## Motion vocabulary
- (88) zoom punch
- (24) whip pan
- (22) parallax
- (18) hard cut
- (15) bounce
- (13) morph
- (10) wipe
- (8) text pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp
- (6) scale pop

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.2 to 1 and opacity from 0 to 1 on an element wrapper using GSAP with transformOrigin center. | timing: duration 0.3s, ease power2.out, delay 0s | use: To instantly hook viewers at the start of a reel or emphasize a primary focal point.
- **Whip Pan**: Translate x from 100vw to 0 with quick motion blur simulation via SVG filters or CSS transitions. | timing: duration 0.4s, ease power2.inOut, delay 0.1s | use: To transition between distinct scenes or screens with high dynamic energy.
- **Parallax Layering**: Move background and foreground elements at staggered X/Y translation rates relative to scroll or timeline progress. | timing: duration 1.5s, ease power1.inOut, delay 0s | use: To create deep spatial dimension and immersive 3D-like motion in 2D graphic layouts.
- **Hard Cut**: Instantly toggle CSS display or visibility properties between frames without transition interpolations. | timing: duration 0.0s, ease linear, delay 0s | use: To match rapid audio beats, fast speech cuts, or punchy comedic timing.
- **Bounce Pop**: Animate element scale from 0 to 1 using a bouncy overshoot easing curve on a centered DOM wrapper. | timing: duration 0.5s, ease back.out(1.7), delay 0.2s | use: To introduce key statistics, badges, or callout icons with playful emphasis.
- **Morph Shape**: Interpolate SVG path `d` attributes smoothly between distinct vector shapes using GSAP MorphSVG plugin. | timing: duration 0.8s, ease power3.inOut, delay 0.1s | use: To seamlessly transform UI wireframes, logos, or abstract graphic elements into one another.
- **Slide Up Reveal**: Translate element Y from 100% to 0% inside a CSS `overflow: hidden` parent container. | timing: duration 0.4s, ease easeOutBack, delay 0.1s | use: To cleanly reveal body text lines, subtitle blocks, or card containers from the bottom edge.
- **Speed Ramp**: Dynamically time-scale a multi-step GSAP timeline to accelerate rapidly from slow playback to high speed. | timing: duration 1.2s, ease power4.inOut, delay 0s | use: To dramatize motion graphics sequences, data charts, or fast-paced screen recordings.
- **Kinetic Bounce Text**: Split text into individual words or characters and animate each sequentially with an overshoot scale and bounce. | timing: duration 0.4s, ease back.out, delay staggered by 0.1s | use: To make caption reading engaging and synchronized with spoken voiceovers.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity up and down in a repeating GSAP yoyo timeline. | timing: duration 1.0s, ease power2.inOut, delay 0s | use: To draw immediate attention to glowing buttons, alert banners, or featured product highlights.
- **Scale Pop Text**: Scale text elements rapidly from 0.8 to 1.0 while shifting fill color to highlight active speech segments. | timing: duration 0.3s, ease easeOutBack, delay 0.0s | use: To highlight spoken keywords dynamically inside high-retention caption styles.
- **Isometric Pan**: Translate an SVG isometric grid group along X and Y axes simultaneously with subtle rotation adjustments. | timing: duration 2.0s, ease power1.inOut, delay 0s | use: To showcase app architectures, city maps, or complex 3D product layouts cleanly.
- **Particle Flow**: Animate multiple small HTML/SVG dots along randomized curved Bézier paths using GSAP staggered tweens. | timing: duration 3.0s, ease linear, delay 0s | use: To add ambient background texture, data streaming visuals, or energetic particle effects.
- **Elastic Wipe**: Clip-path polygon width is animated from 0% to 100% using an elastic spring easing function. | timing: duration 0.6s, ease elastic.out, delay 0.1s | use: To reveal imagery, charts, or transitions with a springy, high-energy spring motion.
