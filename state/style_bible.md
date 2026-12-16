# Style bible (auto)
121 reels with per-reel notes, 161 recipes, 1242 script lines read.

## Rules
- Use high-contrast multi-colour palettes featuring vibrant accents against dark bases; apply reference palettes such as ref-0KdXL8zvEHM (#1A162B, #F39C12, #FFFFFF, #E74C3C, #2ECC71, #34495E), ref-3VMOZK0uzzg (#111111, #42
- Execute energetic core motion vocabulary prioritizing zoom punch, whip pan, and parallax transitions with snappy cubic-bezier or bounce easing under 0.4 seconds per transition.
- Format kinetic text with punchy word-by-word scaling, bounce effects, or heavy black strokes, avoiding plain static captions.
- Structure every script around a high-impact hook in the first 2 seconds, followed by problem, mechanism, proof, and closing with an open loop or payoff.
- Keep script lines strictly under 8 words per line to maintain rapid readability and eye-tracking momentum.
- Cut every 1.5 to 2.5 seconds to maintain high visual fatigue resistance and match upbeat dynamic pacing.
- Layer light background audio or ambient low-fi tracks paired with sharp text pop and bass drop sound effects on reveals.
- Maintain a clean, faceless animated reel builder output by pairing isometric 3D or low-poly visual breakdowns with nostalgic or high-stakes thematic contexts.

## Multi-colour palettes (most hue families first)
- ref-0KdXL8zvEHM: #1A162B #F39C12 #FFFFFF #E74C3C #2ECC71 #34495E
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-H6hyrQUXMkU: #121216 #00E5FF #FFFFFF #FF1744 #FFEA00 #9C27B0
- ref-HsUzw7L56Bc: #87CEEB #FF0000 #FFFFFF #4CAF50 #FFA500 #808080

## Motion vocabulary
- (83) zoom punch
- (24) whip pan
- (22) parallax
- (14) bounce
- (13) morph
- (11) hard cut
- (10) wipe
- (8) text pop
- (7) parallax scroll
- (6) slow-mo ramp
- (5) parallax slide
- (5) paper slide

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.15 to 1.0 on a container using GSAP with an SVG or HTML wrapper. | timing: 0.2s - 0.4s, power2.out, delay 0s | use: Emphasizing sudden impactful words or product reveals.
- **Whip Pan**: Translate x/y rapidly across a wrapper element using CSS transforms driven by GSAP timeline. | timing: 0.3s - 0.5s, power2.inOut, delay 0s | use: Transitioning quickly between distinct scenes or layout blocks.
- **Parallax Scroll**: Move foreground and background elements at differential speeds via CSS transforms bound to scroll or GSAP scrub. | timing: 0.8s - 1.5s, linear, delay 0s | use: Creating depth and immersive storytelling during continuous scrolling.
- **Bounce Pop**: Scale element from 0 to 1 using GSAP with an overshoot bounce curve. | timing: 0.5s - 0.7s, back.out(1.7), delay 0.1s | use: Drawing immediate attention to badges, callouts, or key metrics.
- **Morph Shape**: Interpolate SVG path data using GSAP MorphSVG plugin or CSS clip-path polygon transitions. | timing: 0.6s - 1.0s, power3.inOut, delay 0s | use: Seamlessly transforming abstract icons or branding shapes into new assets.
- **Text Slam**: Drop text characters or words from scale 2.0 and opacity 0 down to normal scale using GSAP. | timing: 0.3s, easeOutBack, delay 0.05s per word | use: Delivering high-energy, aggressive kinetic typography hooks.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity back and forth using an infinite GSAP repeat yoyo. | timing: 1.0s, power1.inOut, delay 0s | use: Highlighting active buttons, CTAs, or glowing background highlights.
- **Speed Ramp**: Transition timeline timescale dynamically from slow to fast using GSAP global timeline adjustments. | timing: 0.4s - 0.8s, power2.out, delay 0s | use: Accelerating action sequences or rapid transition montages.
- **Slide Wipe**: Translate a colored CSS block across the viewport to reveal underlying content underneath. | timing: 0.5s, power2.inOut, delay 0s | use: Wiping cleanly between content panels or text blocks.
- **Typewriter Reveal**: Animate CSS width or character count incrementally inside a fixed-width monospaced container. | timing: 1.2s, linear, delay 0.1s | use: Presenting code, subtitles, or conversational thought-bubbles.
- **Scale Pop Text**: Scale text elements quickly from zero with a bold heavy black stroke applied via CSS. | timing: 0.4s, back.out, delay 0s | use: Punchy kinetic captions requiring instant readability.
- **Isometric Pan**: Rotate container to isometric angles and pan camera coordinates using 3D CSS transforms and GSAP. | timing: 1.0s - 1.5s, power4.inOut, delay 0s | use: Exposing 3D architectural or product grid layouts.
- **Particle Flow**: Render canvas or DOM particle elements and animate coordinates along vector paths using GSAP ticker. | timing: 2.0s+, linear, delay 0s | use: Adding ambient background energy or floating visual dust.
- **Fade Cross**: Cross-fade opacity between two stacked absolute HTML elements using GSAP autoAlpha. | timing: 0.4s - 0.6s, easeInOutQuad, delay 0s | use: Subtle transitions between alternate states or background images.
