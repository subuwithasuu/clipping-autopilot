# Style bible (auto)
107 reels with per-reel notes, 129 recipes, 1108 script lines read.

## Rules
- Use high-contrast multi-colour palettes with at least 4 distinct hue families: Palette 1 (#111111, #F5A623, #FFFFFF, #E74C3C, #3498DB, #2ECC71), Palette 2 (#0a0c14, #00ffcc, #ffffff, #ff3366, #3b82f6, #f59e0b), and Palet
- Execute high-impact motion vocabulary using zoom punches (80+ instances), whip pans, parallax layers, and morphs with snappy, aggressive exponential easing.
- Animate kinetic text with bold entrance styles: use pop-ins, word-by-word bounces, or dark rounded rectangular text slides that scale up on emphasized syllables.
- Structure scripts around an irresistible 5-part hook-to-loop framework: hook within the first 2 seconds, clear problem/mechanism, proof, payoff, and an open-loop or loop transition.
- Keep script lines punchy and concise, averaging 4 to 8 words per line to maintain rapid readability and fast visual turnover.
- Maintain a relentless cut rhythm and pacing with hard cuts or zoom transitions every 1.5 to 2.5 seconds to match the motion-graphics tempo.
- Pair every visual transition and major beat with precise SFX: combine bass drops on reveals, mechanical clicks, and crisp paper rustles or digital hums.
- Ground voice delivery with an energetic, authoritative, and fast-paced tempo that syncs directly to the kinetic text pops and sound effects.

## Multi-colour palettes (most hue families first)
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-H6hyrQUXMkU: #121216 #00E5FF #FFFFFF #FF1744 #FFEA00 #9C27B0
- ref-HsUzw7L56Bc: #87CEEB #FF0000 #FFFFFF #4CAF50 #FFA500 #808080
- ref-VMcyP5tyq_k: #E8D8B8 #FFC107 #FFFFFF #C0392B #2980B9 #34495E

## Motion vocabulary
- (80) zoom punch
- (23) whip pan
- (22) parallax
- (13) morph
- (13) bounce
- (10) wipe
- (9) hard cut
- (8) text pop
- (7) parallax scroll
- (6) slow-mo ramp
- (5) parallax slide
- (5) paper slide

## Technique catalogue
- **zoom punch**: Scale and translate an HTML element or SVG group using GSAP with transformOrigin set to center. | timing: 0.3s duration, power2.out easing, 0s delay | use: To emphasize key moments, transitions, or focal points in fast-paced motion graphics.
- **whip pan**: Quickly translate a container horizontally or vertically across the screen using GSAP with motion blur simulation. | timing: 0.4s duration, power2.inOut easing, 0s delay | use: To connect distant scenes or elements with high energy and speed.
- **parallax**: Move background, midground, and foreground layers at different speeds using GSAP scroll or mouse movement triggers. | timing: 1.2s duration, power1.inOut easing, 0.1s delay | use: To create a sense of depth and 3D space in flat 2D compositions.
- **morph**: Interpolate between two SVG path shapes smoothly using the GSAP MorphSVG plugin. | timing: 0.8s duration, power3.inOut easing, 0s delay | use: To transform icons or UI elements seamlessly into new shapes.
- **bounce**: Animate scale or translateY properties using GSAP with an overshoot easing function. | timing: 0.6s duration, back.out(1.7) easing, 0.2s delay | use: To add a playful, energetic, or tactile feel to UI elements popping onto the screen.
- **wipe**: Animate the width or clip-path property of a reveal container using GSAP. | timing: 0.5s duration, power2.out easing, 0s delay | use: To cleanly reveal text, images, or scene transitions.
- **hard cut**: Instantly toggle CSS display or visibility properties without intermediate transition steps. | timing: 0.0s duration, linear easing, 0s delay | use: To sync precise visual beats with sudden audio cues or fast cuts.
- **text pop**: Scale text elements from 0 to 1 with an overshoot easing using GSAP. | timing: 0.4s duration, back.out easing, 0.1s delay | use: To highlight keywords and punch up kinetic typography.
- **parallax scroll**: Bind CSS transforms of multiple staggered layers to window scroll position using GSAP ScrollTrigger. | timing: 1.0s duration, power1.inOut easing, 0s delay | use: To build immersive, storytelling landing pages or vertical reels.
- **slow-mo ramp**: Gradually decelerate the timeScale or animation progress of a GSAP timeline. | timing: 2.0s duration, power2.inOut easing, 0s delay | use: To draw dramatic focus to a specific action or reveal.
- **paper slide**: Translate layered DOM cards or paper-like elements in from off-screen with drop shadows. | timing: 0.6s duration, power2.out easing, 0.15s delay | use: To present sequential cards, UI mockups, or bullet points.
- **slide up**: Animate translateY from a positive offset to zero with opacity fading in using GSAP. | timing: 0.5s duration, power2.out easing, 0.1s delay | use: To introduce titles, subtitles, or UI containers cleanly from the bottom.
- **scale pop**: Animate element scale from small to full size with elastic overshoot using GSAP. | timing: 0.5s duration, elastic.out easing, 0s delay | use: To draw immediate user attention to badges, notifications, or call-to-action buttons.
- **typewriter text**: Reveal text character by character using a CSS width clip animation or GSAP text plugin. | timing: 1.5s duration, linear easing, 0.05s delay | use: To simulate live typing, code snippets, or conversational storytelling.
