# Style bible (auto)
148 reels with per-reel notes, 198 recipes, 1322 script lines read.

## Rules
- Use a multi-colour palette combining at least 4 distinct hues, avoiding monochromatic blue; use recipes such as 'Neon Arcade' (#121216, #00E5FF, #FFFFFF, #FF1744, #FFEA00, #9C27B0), 'Corporate Pop' (#111111, #4285F4, #FF
- Apply rapid dynamic camera and layer motions led by 'zoom punch' (94 instances) and 'whip pan' (25 instances) for primary transitions, paired with secondary bounce and parallax easing.
- Animate kinetic text using word-by-word highlight pops, scale-ups, or sequential bounces synchronized directly to speech beats, keeping words under 6 per line.
- Structure scripts around an irresistible 5-part loop framework: hook in the first 2 seconds, problem statement, mechanism/proof, payoff, and an organic loop transition.
- Maintain a high-frequency cut rhythm with motion beats or hard cuts occurring every 1 to 2 seconds to maximize audience retention.
- Layer sound design with heavy punch/thud SFX for visual impacts, synchronized bass drops, and clean vocal tracks with subtle room reverb.
- Deliver voiceovers with high-energy urgency, authoritative pacing, or comedic deadpan delivery depending on the niche (finance, history, or survival guides).
- Combine tactile mixed-media aesthetics—such as paper slides, notebook grids, and 3D explainer assets—with vivid illustrative characters.
- Incorporate surprising counterintuitive facts, high-stakes anxiety, or stark visual paradoxes within the opening 2 seconds to force a full re-watch.
- Ensure zero dead frames by defaulting to continuous motion, looping particle flows, or subtle parallax pans during talking-head or archival segments.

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
- (94) zoom punch
- (25) whip pan
- (23) hard cut
- (22) parallax
- (15) bounce
- (13) morph
- (10) text pop
- (10) wipe
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp
- (6) scale pop

## Technique catalogue
- **Zoom Punch**: Scale a container from 1 to 1.2 using GSAP scale with overflow hidden. | timing: 0.3s, power2.out, 0 | use: Emphasizing a key point or creating sudden impact
- **Whip Pan**: Rapidly translate X or Y coordinates of a wrapper element. | timing: 0.4s, power2.inOut, 0 | use: Fast transitions between different scenes or subjects
- **Parallax Slide**: Move background and foreground layers at different speeds using GSAP xPercent. | timing: 0.8s, power2.out, 0 | use: Adding depth to static images or backgrounds
- **Bounce Pop**: Animate scale from 0 to 1.1 then back to 1 using back.out. | timing: 0.5s, back.out(1.7), 0 | use: Introducing new elements or icons with energy
- **Morph Transition**: Animate SVG path data using GSAP MorphSVGPlugin. | timing: 0.6s, power2.inOut, 0 | use: Seamlessly transforming one shape into another
- **Text Pop**: Stagger scale and opacity of individual characters from 0 to 1. | timing: 0.2s, back.out, 0.05 | use: Highlighting spoken words in sync with audio
- **Wipe**: Animate a CSS clip-path or a covering div's width from 0% to 100%. | timing: 0.5s, power2.inOut, 0 | use: Cleaning the screen for a new section
- **Slow-mo Ramp**: Vary the timeScale of a GSAP timeline from 1.0 to 0.2. | timing: 1.2s, power2.inOut, 0 | use: Adding dramatic tension or detail to a movement
- **Scale Pop**: Quickly scale an element up and down using a short duration. | timing: 0.2s, power2.out, 0 | use: Adding a rhythmic pulse to visual elements
- **Paper Slide**: Translate a div with a paper-texture background across the viewport. | timing: 0.6s, power2.out, 0 | use: Creating a tactile, analog feel for transitions
- **Glow Pulse**: Animate CSS filter drop-shadow or box-shadow blur radius. | timing: 1.0s, power1.inOut, 0 | use: Drawing attention to a specific UI element or button
- **Isometric Pan**: Rotate container 45deg and animate X/Y translation. | timing: 1.5s, power2.inOut, 0 | use: Showing a 3D-like overview of a layout
- **Particle Flow**: Animate multiple small SVG circles along a path with staggered delays. | timing: 2.0s, linear, 0.1 | use: Adding ambient movement or directional flow
- **Typewriter Text**: Animate the width of a container from 0 to 100% with steps(). | timing: 0.1s, linear, 0 | use: Simulating real-time typing or data entry
