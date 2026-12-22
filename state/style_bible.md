# Style bible (auto)
141 reels with per-reel notes, 191 recipes, 1300 script lines read.

## Rules
- Use vibrant multi-colour palettes across minimum 4 hue families per reel, never rely on monochromatic blue (e.g. palette ref-WyFxSq21vrE: #2c3e50, #e74c3c, #ffffff, #3498db, #f1c40f, #27ae60; ref-0KdXL8zvEHM: #1A162B, #F
- Drive engagement using rapid zoom punches (91 documented instances) and whip pans as primary transition mechanics.
- Incorporate bouncy, elastic easing on scale pops and text elements rather than rigid linear transitions.
- Animate kinetic text with word-by-word highlight pops or sequential bounce reveals synchronized to audio beats.
- Structure the script to deliver an undeniable hook in the first 2 seconds, followed by problem, proof, and a satisfying loop.
- Keep individual script lines under 12 words to maintain high read-rate retention on vertical video formats.
- Cut between visual scenes at a rapid rhythm of 1 to 2 seconds per shot to prevent viewer drop-off.
- Layer subtle lo-fi background audio or warm ambient hums underneath crisp comedic or text-pop sound effects.
- Combine minimalist 3D vector graphics or isometric layouts with high-stakes psychological secrets, scale comparisons, or counterintuitive facts.
- Open information loops instantly in the hook (e.g., questions, dramatic statistics, or direct warnings) and resolve them by the final payoff.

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
- (91) zoom punch
- (24) whip pan
- (22) parallax
- (21) hard cut
- (15) bounce
- (13) morph
- (10) wipe
- (9) text pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp
- (6) scale pop

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.2 to 1 with GSAP using a centered transform origin. | timing: duration 0.3s, ease power2.out, delay 0s | use: Emphasizing a key statement or sudden subject change.
- **Whip Pan**: Translate container X-axis rapidly off-screen and back using CSS transform with GSAP. | timing: duration 0.4s, ease power2.inOut, delay 0s | use: Transitioning quickly between distinct scenes or topics.
- **Parallax Scroll**: Move layered SVG elements at differing vertical speeds via GSAP ScrollTrigger or ticker. | timing: duration 1.5s, ease linear, delay 0s | use: Creating depth in flat background illustrations or infographics.
- **Hard Cut**: Toggle element display or opacity instantly from 0 to 1 without transition interpolation. | timing: duration 0.0s, ease linear, delay 0s | use: Matching beat drops or rapid list item reveals.
- **Bounce Text**: Animate text elements using GSAP with overshoot easing for a springy arrival. | timing: duration 0.5s, ease back.out(1.7), delay 0.1s | use: Displaying playful headings or energetic call-to-action words.
- **Morph Shape**: Interpolate SVG path data between two shapes using GSAP Flip or MorphSVG plugin. | timing: duration 0.8s, ease power3.inOut, delay 0s | use: Transforming UI icons or abstract shapes smoothly into one another.
- **Wipe Transition**: Animate a CSS clip-path polygon or rect across the element width. | timing: duration 0.6s, ease power2.out, delay 0s | use: Revealing new interface panels, charts, or split-screen comparisons.
- **Text Pop**: Scale text from 0 to 1 with a quick overshoot easing curve on each word. | timing: duration 0.35s, ease easeOutBack, delay 0.05s | use: Highlighting vocabulary words or high-impact numbers sequentially.
- **Slide Up**: Translate element Y-axis from offset position to 0 with fade-in opacity. | timing: duration 0.5s, ease power2.out, delay 0.1s | use: Introducing subtitle lines, bullet points, or footer badges.
- **Slow-Mo Ramp**: Gradually decrease timeline timeScale parameter using GSAP for cinematic slowdowns. | timing: duration 2.0s, ease power1.inOut, delay 0.5s | use: Focusing attention on intricate data visualizations or product details.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity in a repeating yoyo loop. | timing: duration 1.0s, ease easeInOutQuad, delay 0s | use: Drawing the user eye to active buttons, badges, or warnings.
- **Typewriter Text**: Reveal text string characters progressively using a CSS steps() function or GSAP ticker. | timing: duration 1.2s, ease linear, delay 0.2s | use: Simulating terminal commands, code snippets, or narrative captions.
- **Isometric Pan**: Rotate and translate an isometric SVG scene container across X and Y axes. | timing: duration 1.5s, ease power2.inOut, delay 0s | use: Navigating complex architectural layouts or isometric UI modules.
- **Particle Flow**: Animate multiple small SVG circles along curved motion paths with randomized delays. | timing: duration 2.5s, ease linear, delay 0s | use: Adding atmospheric background motion to tech or data reels.
