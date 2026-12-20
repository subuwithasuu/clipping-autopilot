# Style bible (auto)
133 reels with per-reel notes, 183 recipes, 1277 script lines read.

## Rules
- Apply a vibrant multi-colour palette across every scene using distinct hex combinations such as dark bases with neon accents (e.g., #1A162B with #F39C12, #FFFFFF, #E74C3C, #2ECC71, #34495E; #121216 with #00E5FF, #FFFFFF,
- Execute rapid camera movements centered on zoom punches (weight 87) paired with whip pans (24) and parallax depth (22) for continuous visual momentum.
- Animate kinetic text with dynamic scale pops, heavy black strokes, or sequential word bounces that match spoken pacing instantly.
- Deliver the hook within the first 2 seconds using a high-impact visual stat, bold question, or extreme scale comparison.
- Structure every script via the viral formula: hook > problem > mechanism/proof > payoff > loop.
- Keep individual script lines under 10 words to maintain high information density and reading velocity.
- Maintain an aggressive cut rhythm with transitions every 1 to 2 seconds to eliminate dead air and maximize audience retention.
- Incorporate layered audio featuring a quirky upbeat or low-fi background track combined with crisp text-pop and mechanical SFX.
- Utilize smooth easing curves for all object morphs, slides, and parallax pans to prevent jarring visual friction.
- Open a loop in the final script line to drive seamless reel looping and organic algorithmic shares.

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
- (87) zoom punch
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
- **Zoom Punch**: Animate scale from 1.15 to 1 using GSAP with transformOrigin center. | timing: 0.25s, power2.out, delay 0s | use: Emphasizing sudden narrative shifts or focal points.
- **Whip Pan**: Translate x from -100% to 0% with blur filter interpolation via GSAP. | timing: 0.4s, power2.inOut, delay 0s | use: Transitioning rapidly between distinct scenes or topics.
- **Parallax Scroll**: Bind multi-layered DOM elements to scroll progress with varying GSAP scrub speeds. | timing: 1.0s, ease-out, delay 0s | use: Creating immersive depth and spatial dimension.
- **Hard Cut**: Toggle element display or opacity instantly via CSS class switching. | timing: 0.0s, linear, delay 0s | use: Maintaining strict rhythm on beat drops.
- **Bounce Pop**: Scale element from 0 to 1 using GSAP back.out easing for overshoot. | timing: 0.5s, back.out(1.7), delay 0.1s | use: Injecting high-energy personality into UI elements or icons.
- **Morph Shape**: Interpolate SVG path data attributes smoothly using GSAP MorphSVG plugin. | timing: 0.6s, power3.inOut, delay 0s | use: Transforming abstract shapes into recognizable icons seamlessly.
- **Dynamic Wipe**: Animate CSS clip-path polygon or inset from 0% to 100% width. | timing: 0.4s, power2.inOut, delay 0s | use: Revealing text blocks or UI cards cleanly.
- **Kinetic Scale Text**: Animate individual span opacity and scale up from 0.9 with heavy stroke. | timing: 0.3s, easeOutBack, delay 0.05s per word | use: Highlighting spoken keywords in short-form captions.
- **Glow Pulse**: Animate CSS box-shadow blur and spread radius infinitely using GSAP yoyo. | timing: 0.8s, power1.inOut, delay 0s | use: Attracting attention to call-to-action buttons.
- **Slide Up Reveal**: Translate y from 50px to 0 with simultaneous opacity fade-in. | timing: 0.4s, power2.out, delay 0.2s | use: Bringing in bullet points or lower thirds gracefully.
- **Slow-Mo Speed Ramp**: Tween timeline timeScale from 0.2 to 1.0 dynamically using GSAP. | timing: 1.2s, power4.inOut, delay 0s | use: Dramatizing action sequences or intricate motion graphics.
- **Elastic Pop-In**: Scale element from 0 to 1 using GSAP elastic.out for spring physics. | timing: 0.8s, elastic.out, delay 0s | use: Creating playful, tactile feedback for successful user actions.
- **Map Pan**: Translate SVG container x and y coordinates across large coordinate space. | timing: 1.5s, power2.inOut, delay 0s | use: Guiding viewer's eye across geographic or infographic layouts.
- **Typewriter Text**: Animate CSS width or steps() character reveal on monospaced font container. | timing: 0.6s, linear, delay 0.1s | use: Simulating live data entry, code typing, or terminal outputs.
