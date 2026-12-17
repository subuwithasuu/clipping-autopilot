# Style bible (auto)
121 reels with per-reel notes, 164 recipes, 1242 script lines read.

## Rules
- Use high-contrast multi-color palettes: Palette A (#1A162B, #F39C12, #FFFFFF, #E74C3C, #2ECC71, #34495E), Palette B (#111111, #F5A623, #FFFFFF, #E74C3C, #3498DB, #2ECC71), or Palette C (#121216, #00E5FF, #FFFFFF, #FF1744
- Animate with fast zoom punches (83 occurrences in study), whip pans, and parallax slides executed under 0.4 seconds per transition with strong spring easing.
- Apply kinetic text featuring heavy black strokes, words scaling up on appearance, or centering inside rounded pill boxes that pop on word delivery.
- Structure scripts with a hook in the first 2 seconds, followed by a problem, mechanism/proof, and a loop-driven payoff.
- Keep script lines between 3 to 9 words maximum to maintain rapid readability and match tight visual cuts.
- Cut rhythm must match visual beats every 1.5 to 2.5 seconds using hard cuts, wipes, or morphs to sustain retention.
- Include distinct audio layers: light background music or low-fi hums paired with crisp text-pop and bass-drop sound effects on major visual reveals.
- Deliver voiceovers with a high-energy, narrative cadence that opens an immediate knowledge loop regarding technical mechanisms, case files, or life hacks.
- Combine nostalgic or playful micro-animations (retro pixels, low-poly 3D models) with high-stakes explanatory topics to maximize viewer engagement.
- Ensure every reel ends with a satisfying mechanical resolution or open loop designed to drive profile visits and looped replays.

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
- **Zoom Punch**: Scale element from 1.2 to 1 using GSAP scale property on a wrapper div with overflow hidden. | timing: duration 0.2s, power2.out, delay 0s | use: Emphasizing a key point, transition, or beat drop.
- **Whip Pan**: Translate x-axis rapidly from 100vw to 0 using GSAP x percent with motion blur filter simulation. | timing: duration 0.3s, power2.inOut, delay 0s | use: Moving quickly between different scenes or comparison subjects.
- **Parallax Layering**: Move multiple absolute positioned elements at varying speeds along the y-axis on mouse or scroll trigger. | timing: duration 0.8s, power3.inOut, delay 0.1s | use: Creating depth and immersive storytelling in background graphics.
- **Bounce Pop**: Scale element from 0 to 1 using GSAP scale with an overshoot back easing function. | timing: duration 0.5s, back.out(1.7), delay 0s | use: Introducing badges, stickers, or important UI callouts.
- **Morph Shape**: Interpolate SVG path data d attribute smoothly using GSAP MorphSVGPlugin. | timing: duration 0.6s, power2.inOut, delay 0.2s | use: Transforming icons or abstract shapes into new visual metaphors.
- **Hard Cut**: Toggle CSS display block and none or visibility instantly without transition properties. | timing: duration 0s, linear, delay 0s | use: Rapid-fire pacing matching aggressive beat cuts.
- **Slide Wipe**: Translate element along x-axis from -100% to 0% with CSS overflow hidden container reveal. | timing: duration 0.4s, easeOutBack, delay 0s | use: Revealing text blocks or UI cards horizontally.
- **Text Scale Pop**: Animate individual text span tags scale and opacity from 0 to 1 sequentially with stagger. | timing: duration 0.3s, back.out(1.7), delay 0.05s | use: Highlighting kinetic typography words for high viewer retention.
- **Slow-Mo Ramp**: Interpolate timeline timeScale property smoothly from high speed down to 0.2 over duration. | timing: duration 1.2s, power1.inOut, delay 0s | use: Dramatic slowdowns on critical product features or reveals.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity back and forth using GSAP repeating yoyo timeline. | timing: duration 0.8s, easeInOutQuad, delay 0s | use: Drawing attention to CTA buttons or glowing neon graphic elements.
- **Isometric Pan**: Animate CSS transform rotateX, rotateZ, and translation on an isometric container. | timing: duration 1.0s, power2.out, delay 0s | use: Showcasing 3D UI layouts, maps, or architectural motion graphics.
- **Particle Flow**: Generate HTML canvas particle array updated per requestAnimationFrame with velocity vectors. | timing: duration 2.0s, linear, delay 0s | use: Adding atmospheric background motion and ambient visual texture.
- **Typewriter Reveal**: Animate CSS clip-path inset or character count string length from 0 to 100% linearly. | timing: duration 0.5s, linear, delay 0.02s | use: Displaying conversational captions or code typing sequences.
- **Fade Dissolve**: Transition CSS opacity from 0 to 1 on container element with absolute positioning overlap. | timing: duration 0.4s, power2.out, delay 0s | use: Smooth, subtle scene transitions without jarring motion.
