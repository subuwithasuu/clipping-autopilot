# Style bible (auto)
161 reels with per-reel notes, 211 recipes, 1369 script lines read.

## Rules
- Apply vibrant multi-colour palettes featuring high-contrast dark backgrounds and neon accents (e.g., #2C3E50/#E74C3C/#FFFFFF, #111111/#F5A623/#FFFFFF/#E74C3C, or #1A1A1A/#FFCC00/#FFFFFF/#D92B2B).
- Animate using rapid motion-graphics verbs like zoom punches (105 uses), whip pans, hard cuts, and parallax scrolls with snappy exponential easing under 0.4s per transition.
- Render kinetic text as centered pop-in words flashing on every beat, scaling up individually as spoken, or contained within high-contrast rectangular banners.
- Structure every script for viral retention using a strict formula: hook in the first 2 seconds, open a psychological loop, keep line lengths under 7 words, and deliver an instant payoff or loop.
- Cut and transition on every primary beat or 1-second interval to maintain maximum visual velocity and prevent drop-off.
- Sync heavy audio elements—such as phonk bass drops, low-frequency drones, or sharp metallic hits—directly with visual impacts and text pops.
- Incorporate dual-layer dynamic soundscapes combining light background audio or clean vocal tracks with synchronized physical impact sound effects.
- Deliver voiceovers with high-energy, clean, direct address and crisp room reverb to command immediate attention.
- Layer background context using split-screen elements, blurred monochrome side panels, or framing graphics to enhance visual density.
- Design hooks around curiosity gaps, relatable psychological trivia, comparative archetypes, or dramatic visual juxtapositions.

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-C1KbBLx6u-4: #E8F0F2 #FF4B6C #FFFFFF #6C5CE7 #FDCB6E #00CEC9
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF

## Motion vocabulary
- (105) zoom punch
- (29) whip pan
- (26) hard cut
- (24) parallax
- (19) bounce
- (13) morph
- (11) text pop
- (10) wipe
- (8) scale pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp

## Technique catalogue
- **zoom punch**: Scale SVG element from 0.8 to 1.2 with GSAP to() quickly. | timing: 0.3s power2.out delay 0 | use: Emphasize a beat or punchline moment.
- **whip pan**: Translate X container rapidly with GSAP and motion blur CSS. | timing: 0.4s power2.inOut delay 0 | use: Transition between scenes with high energy.
- **hard cut**: Swap visibility of HTML divs instantly using GSAP set(). | timing: 0s linear delay 0 | use: Change topic abruptly without transition.
- **parallax**: Move background layers at different speeds via GSAP scrollTrigger. | timing: 1s power2.out delay 0 | use: Add depth to scrolling sections.
- **bounce**: Animate scale with back.out easing using GSAP to(). | timing: 0.6s back.out(1.7) delay 0 | use: Reveal icons or buttons playfully.
- **morph**: Morph SVG paths with GSAP MorphSVGPlugin over duration. | timing: 0.8s power2.inOut delay 0 | use: Transform one shape into another smoothly.
- **text pop**: Scale text from 0 to 1 with GSAP stagger. | timing: 0.4s power2.out delay 0.1 | use: Highlight keywords on beat.
- **wipe**: Animate clip-path width with GSAP from left to right. | timing: 0.5s power2.out delay 0 | use: Transition between full-screen panels.
- **scale pop**: Scale element up then down with GSAP repeat yoyo. | timing: 0.3s back.out delay 0 | use: Emphasize incoming notifications or badges.
- **parallax scroll**: Bind layer translateY to scroll progress using GSAP scrollTrigger. | timing: 1.5s power2.out delay 0 | use: Create depth in long scrolling reels.
- **slide up**: Translate Y from 100% to 0 with GSAP from(). | timing: 0.5s power2.out delay 0.1 | use: Bring cards or modals into view.
- **slow-mo ramp**: Time-scale GSAP timeline from 1 to 0.25 mid-animation. | timing: 1s easeInOutQuad delay 0 | use: Highlight dramatic action moments.
- **fade**: Animate opacity from 0 to 1 with GSAP autoAlpha. | timing: 0.6s power2.out delay 0 | use: Softly introduce or remove elements.
- **particle flow**: Animate SVG circles along path with GSAP MotionPathPlugin. | timing: 2s linear delay 0 | use: Decorate backgrounds with ambient motion.
