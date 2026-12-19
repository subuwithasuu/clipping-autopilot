# Style bible (auto)
128 reels with per-reel notes, 176 recipes, 1260 script lines read.

## Rules
- Always use multi-colour vibrant palettes, never blue-only; apply recipes like 'Neo Tokyo' (#1A162B, #F39C12, #FFFFFF, #E74C3C, #2ECC71, #34495E), 'Google Tech' (#111111, #4285F4, #FFFFFF, #EA4335, #FBBC05, #34A853), or '
- Drive fast visual retention using high-impact motion primitives: zoom punch (85 occurrences), whip pan (24), parallax (22), and hard cut (16).
- Animate text with heavy kinetic treatments: scale words up quickly upon appearance with heavy black stroke, slam words onto screen one by one, or apply crisp white font fading instantly inside a centered pill box.
- Structure scripts using the viral formula: hook > problem > proof > payoff > loop, ensuring the hook lands within the first 2 seconds.
- Keep script lines ultra-concise (average 3-7 words per line) to maintain rapid cognitive processing and high information density.
- Combine a low background hum or warm ambient track with contextual punchy SFX (subtle pops per word, bass drops on reveals, and text pop audio).
- Vary cut rhythms dynamically by matching hard cuts and slow-mo ramps to mechanical movements or data drops every 1 to 2 seconds.
- Implement open loops and curiosity gaps in the opening hook (e.g., impossible physics, secret histories, paradoxical stats) to drive 100%+ completion rates and replays.
- Keep voice delivery authoritative, fast-paced, and concise, matching the exact rhythm of the on-screen text pops and graphic reveals.
- Use isometric pans, paper slides, and morph transitions to transition between complex data visualizations and miniature model breakdowns seamlessly.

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
- (85) zoom punch
- (24) whip pan
- (22) parallax
- (16) hard cut
- (15) bounce
- (13) morph
- (10) wipe
- (8) text pop
- (7) parallax scroll
- (6) slow-mo ramp
- (5) parallax slide
- (5) paper slide

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.3 to 1 and opacity from 0 to 1 on a wrapper div using GSAP. | timing: duration 0.25s, easing power2.out, delay 0s | use: To instantly grab attention at the very start of a reel or scene change.
- **Whip Pan**: Translate x from 100vw to 0 with a motion blur filter applied via CSS and GSAP. | timing: duration 0.35s, easing power2.inOut, delay 0s | use: To transition rapidly between two different subjects or scenes horizontally.
- **Parallax Scroll**: Translate multiple background and foreground layers at varying speeds on scroll or timeline using GSAP ScrollTrigger. | timing: duration 1.0s, easing linear, delay 0s | use: To create depth and immersive vertical movement in motion graphics.
- **Hard Cut**: Instantly toggle CSS display property between none and block without transition. | timing: duration 0s, easing linear, delay 0s | use: To match fast-paced, high-energy beat drops in background audio.
- **Bounce Pop**: Animate scale from 0 to 1 using GSAP with a bouncy overshoot easing function. | timing: duration 0.4s, easing back.out(1.7), delay 0.1s | use: To make UI elements, icons, or badges feel tactile and energetic.
- **Morph Shape**: Tween SVG path data attributes smoothly between two distinct shapes using GSAP MorphSVG plugin. | timing: duration 0.6s, easing power3.inOut, delay 0s | use: To fluidly transform icons or logos into new graphical representations.
- **Wipe Transition**: Animate a CSS clip-path inset or polygon property across the element container. | timing: duration 0.5s, easing ease-out, delay 0s | use: To reveal new scenes or text blocks with a clean geometric edge.
- **Kinetic Text Slam**: Animate scale from 3 to 1 and opacity from 0 to 1 quickly on individual words using GSAP. | timing: duration 0.2s, easing easeOutBack, delay staggered by 0.15s | use: To emphasize high-impact statements or punchy spoken words.
- **Slow-Mo Ramp**: Animate timeScale of a GSAP timeline smoothly from fast to slow. | timing: duration 1.5s, easing power2.out, delay 0s | use: To dramaticize a key action moment or highlight a product detail.
- **Pill Box Text Fade**: Animate opacity and scale of a rounded pill background containing centered crisp text. | timing: duration 0.3s, easing power1.inOut, delay 0s | use: To display minimal subtitles or chapter titles cleanly without clutter.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity in a repeating yoyo GSAP timeline. | timing: duration 0.8s, easing easeInOutQuad, delay 0s | use: To draw focus to a specific call-to-action button or highlighted graphic.
- **Particle Flow**: Animate multiple small HTML/SVG dots along random curved paths using GSAP stagger and motion path. | timing: duration 2.0s, easing linear, delay staggered by 0.05s | use: To add ambient background energy and organic motion to a scene.
- **Slide Up Reveal**: Translate y from 100% to 0% inside a CSS overflow hidden container. | timing: duration 0.4s, easing power2.out, delay 0.1s | use: To cleanly introduce secondary headers, lists, or UI panels from the bottom.
- **Typewriter Text**: Animate CSS width or character count incrementally on a monospace text element. | timing: duration 1.2s, easing linear, delay 0s | use: To simulate live typing for questions, code snippets, or conversational prompts.
