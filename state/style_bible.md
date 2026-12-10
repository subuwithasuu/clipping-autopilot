# Style bible (auto)
87 reels with per-reel notes, 106 recipes, 557 script lines read.

## Rules
- Use high-contrast multi-color palettes from the studied set, never blue-only; apply recipes such as ref-3VMOZK0uzzg (#111111, #4285F4, #FFFFFF, #EA4335, #FBBC05, #34A853), ref-Df7XLnBjv7C (#000000, #FF00FF, #FFFFFF, #FF0
- Drive visual momentum using the core motion vocabulary: primary 'zoom punch' for emphasis (67 instances), 'whip pan' for transitions (22 instances), and 'parallax' for depth (18 instances).
- Animate text with kinetic pop-ins, typewriter reveals, or dark rounded rectangles sliding in with white sans-serif text and active keyword color changes or highlight pills.
- Structure every script around a high-retention narrative arc: hook in the first 2 seconds, open loop, problem/mechanism, proof, and a final payoff or loop.
- Keep script lines punchy and concise, averaging 5 to 10 words per line for rapid reading speed across 557+ read lines.
- Pace the edits and cuts aggressively to match a 0.2 to 1.5 second interval, using zoom punches and scale pops to maintain high viewer retention.
- Layer sound design with a subtle low bass hum or digital atmospheric hum combined with crisp UI click SFX and mechanical tech underscores.
- Pair modern, fast-paced voiceover delivery directly with sequentially popping text or active keyword highlighting to synchronize audio and visual cues.
- Incorporate nostalgic retro or pixel art aesthetics combined with clean engineering visualizations to maximize engagement in explainer and true-crime formats.
- Never use plain or single-tone backgrounds; anchor every scene with deep dark foundations (#0A0C14, #121212, #000000) paired with vibrant neon or primary accent colors.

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
- **Zoom Punch**: Animate scale from 1.3 to 1 and opacity from 0 to 1 on a main container using GSAP. | timing: duration 0.25s, power2.out, delay 0.0s | use: Opening a scene or emphasizing a key focal shift.
- **Whip Pan**: Translate x from 100vw to 0 with heavy motion blur simulated via scaleX distortion. | timing: duration 0.3s, power2.inOut, delay 0.0s | use: Transitioning rapidly between two distinct conceptual panels.
- **Parallax Depth Layering**: Translate foreground, midground, and background elements at differing mouse or scroll speeds using GSAP ticker. | timing: duration 1.2s, power1.inOut, delay 0.1s | use: Creating immersive depth in flat vector motion graphics.
- **Elastic Bounce Pop**: Scale element from 0 to 1 with an overshooting spring effect using GSAP back easing. | timing: duration 0.5s, back.out(1.7), delay 0.05s | use: Highlighting numbers, badges, or callout UI elements.
- **Morph Shape Transition**: Interpolate SVG path data 'd' attribute smoothly between two distinct vector states. | timing: duration 0.8s, power3.inOut, delay 0.0s | use: Visually transforming one icon or concept directly into another.
- **Speed Ramp Cut**: Sequence multiple quick scale and translation tweens shortening in duration to build momentum. | timing: duration 0.15s, power4.inOut, delay 0.0s | use: Dropping beats or accelerating fast-paced instructional reels.
- **Typewriter Reveal**: Animate CSS clip-path inset or character span opacities sequentially along a text string. | timing: duration 0.04s per char, linear, delay staggered 0.03s | use: Displaying code snippets, definitions, or conversational hooks.
- **Active Pill Highlight**: Scale width and opacity of a background rounded rectangle div behind active text spans. | timing: duration 0.3s, power2.out, delay 0.1s | use: Karaoke-style captioning where spoken words require visual focus.
- **Isometric Pan**: Rotate container along X and Y axes while sliding position coordinates across an isometric grid. | timing: duration 1.0s, power2.inOut, delay 0.2s | use: Presenting architectural layouts, app interfaces, or data dashboards.
- **Particle Flow Stream**: Animate multiple SVG circles along curved motion paths with randomized scale and fade values. | timing: duration 2.0s, none, delay staggered 0.1s | use: Background ambiance or showing data/energy transfer visually.
- **Slide Up Stagger**: Translate Y from 40px to 0 and fade opacity from 0 to 1 across grouped list items. | timing: duration 0.4s, back.out, delay staggered 0.08s | use: Listing features, steps, or bullet points dynamically.
- **Scale Pop Badge**: Quickly scale element from zero past 1.1 back to 1 using elastic bounce physics. | timing: duration 0.6s, elastic.out, delay 0.1s | use: Drawing sudden attention to discounts, alerts, or new notifications.
- **Page Slide Wipe**: Translate full-screen panel across viewport revealing underlying content using heavy ease. | timing: duration 0.5s, expo.inOut, delay 0.0s | use: Hard chapter changes or moving between macro sections in a reel.
- **Boxed Pixel Switch**: Toggle visibility and step clip-path coordinates on retro monospace text blocks instantly. | timing: duration 0.0s, none, delay 0.0s | use: Retro UI designs, glitch effects, or terminal-style output displays.
