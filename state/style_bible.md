# Style bible (auto)
114 reels with per-reel notes, 142 recipes, 1130 script lines read.

## Rules
- Use high-contrast multi-color palettes across at least 4 hue families; never rely on single-hue blue-only designs (e.g., ref-3VMOZK0uzzg: #111111, #4285F4, #FFFFFF, #EA4335, #FBBC05, #34A853; ref-VDwibVnEVxY: #121212, #f
- Execute high-impact motion vocabulary emphasizing rapid zoom punches (83 occurrences), whip pans (24), parallax layers (22), and snappy bounces (14) with aggressive spring-physics easing.
- Structure kinetic text with bold entrance animations—slamming onto the screen one by one, scaling up quickly with heavy strokes, or utilizing centered pill boxes with instant fades.
- Keep script lines punchy and concise, averaging 4 to 8 words per line to maintain ultra-fast visual reading speed.
- Open every video with a high-stakes hook in the first 2 seconds, immediately establishing a question, problem, or visually arresting state.
- Build script architectures around a clear psychological loop: hook -> problem -> mechanism/proof -> payoff -> loop.
- Integrate precise sound design featuring subtle word-pop SFX, low-frequency ambient hums, or rhythmic bass drops on critical visual reveals.
- Vary cut rhythm between fast 0.5s-1s hard cuts during technical breakdowns and smooth slow-mo ramps for emotional or explosive reveals.
- Deliver voiceovers with an authoritative, energetic, and rapid cadence with zero dead air between sentences.
- Design loops into the final frame so the concluding script line or visual state transitions seamlessly back into the opening hook.

## Multi-colour palettes (most hue families first)
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-H6hyrQUXMkU: #121216 #00E5FF #FFFFFF #FF1744 #FFEA00 #9C27B0
- ref-HsUzw7L56Bc: #87CEEB #FF0000 #FFFFFF #4CAF50 #FFA500 #808080
- ref-VDwibVnEVxY: #121212 #ff3b30 #ffffff #34c759 #007aff #ffcc00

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
- **Zoom Punch**: Animate scale and opacity from 1.2 to 1 with power2.out easing using GSAP. | timing: duration 0.3s, easing power2.out, delay 0.0s | use: Emphasizing sudden shifts or focal points in viral motion reels.
- **Whip Pan**: Rapid horizontal translation using GSAP x percent from 100 to 0 with power2.inOut. | timing: duration 0.4s, easing power2.inOut, delay 0.0s | use: Transitioning swiftly between distinct scenes or visual subjects.
- **Parallax Slide**: Multi-layered CSS absolute elements translated at staggered speeds via GSAP timeline. | timing: duration 1.2s, easing power2.out, delay 0.1s | use: Creating depth and dimensional separation in UI or graphic showcases.
- **Bounce Pop-in**: Scale animation from 0 to 1 using GSAP back.out(1.7) for an energetic overshoot. | timing: duration 0.5s, easing back.out(1.7), delay 0.2s | use: Highlighting key titles, badges, or call-to-action elements dynamically.
- **Speed Ramp**: Dynamic timeline scaling adjusting timeScale smoothly across sequential tween blocks. | timing: duration 1.5s, easing power4.inOut, delay 0.0s | use: Sustaining high engagement through rhythmic acceleration and deceleration.
- **Glow Pulse**: CSS box-shadow or SVG filter blur animated with GSAP repeating yoyo loop. | timing: duration 0.8s, easing power1.inOut, delay 0.0s | use: Drawing immediate viewer attention to interactive buttons or highlights.
- **Typewriter Reveal**: CSS width clipping mask or character-by-character span opacity reveal via GSAP. | timing: duration 1.0s, easing linear, delay 0.0s | use: Displaying punchy conversational subtitles or narrative hooks cleanly.
- **Isometric Pan**: Simultaneous rotationX, rotationY, and translation on SVG container using GSAP. | timing: duration 1.4s, easing power3.inOut, delay 0.0s | use: Presenting 3D architecture, maps, or product mockups in motion.
- **Morph SVG**: GSAP Flip plugin or MorphSVG plugin interpolating path d-attributes smoothly. | timing: duration 0.8s, easing power2.inOut, delay 0.0s | use: Seamlessly transforming brand logos or abstract icons into new shapes.
- **Particle Flow**: HTML5 Canvas or DOM particle array driven by a requestAnimationFrame loop and GSAP. | timing: duration 2.0s, easing linear, delay 0.0s | use: Adding atmospheric background energy and dynamic texture to reels.
