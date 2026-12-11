# Style bible (auto)
114 reels with per-reel notes, 139 recipes, 1130 script lines read.

## Rules
- Use high-contrast multi-colour palettes containing at least 4 distinct hues, such as ref-3VMOZK0uzzg (#111111, #4285F4, #FFFFFF, #EA4335, #FBBC05, #34A853), ref-fDSsXQXbiJNo (#0a0c14, #00ffcc, #ffffff, #ff3366, #3b82f6, 
- Execute dynamic camera and graphic motions prioritizing zoom punches (83 occurrences), whip pans (24), and parallax layers (22), utilizing snappy cubic-bezier easing for high-energy momentum.
- Animate kinetic text with bold per-word pop-ins, heavy strokes, or centered pill containers, making words slam or scale up rapidly on screen for maximum readability.
- Structure every script to deliver an immediate hook in the first 2 seconds, followed by a clear problem-mechanism-proof arc and a satisfying loop-back payoff.
- Keep script lines short and punchy, averaging 4 to 8 words per line to maintain rapid cognitive processing and match the kinetic text pacing.
- Establish an aggressive cut rhythm with transitions averaging under 1.5 seconds per scene, utilizing hard cuts, slide wipes, and paper slides to maintain relentless visual engagement.
- Enhance spatial transitions and text appearances with subtle pop sound effects, bass drops on reveals, and low-fi ambient or upbeat background tracks.
- Deliver voiceover narration at a fast, confident, and conversational tempo with clean highs and zero dead air between sentences.
- Integrate retro pixel art or low-poly vector aesthetics with real-world technical or scientific breakdowns to capture viewer curiosity instantly.
- Design loops by ensuring the final frame or script line seamlessly transitions back to the opening hook question or visual card.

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
- **zoom punch**: Animate element scale from 1.2 to 1 using GSAP with transformOrigin center. | timing: duration 0.3s, easing power2.out, delay 0s | use: To emphasize sudden impactful moments or transitions.
- **whip pan**: Animate element x position rapidly across the screen with high velocity. | timing: duration 0.4s, easing power2.inOut, delay 0s | use: To connect two distinct scenes with high energy.
- **parallax**: Translate multiple layered elements at varying speeds relative to scroll or mouse movement. | timing: duration 0.8s, easing power2.out, delay 0.1s | use: To create depth and immersive 3D space in 2D layouts.
- **bounce**: Animate element scale or y position using back.out easing for an overshoot effect. | timing: duration 0.5s, easing back.out(1.7), delay 0.2s | use: To add playful and energetic character to UI elements or text.
- **morph**: Interpolate SVG path data between two shapes smoothly using GSAP MorphSVG plugin. | timing: duration 0.6s, easing power3.inOut, delay 0s | use: To seamlessly transform icons or graphical assets into new forms.
- **hard cut**: Toggle element visibility instantly without transition properties or GSAP delay. | timing: duration 0.0s, easing linear, delay 0s | use: To create abrupt changes in rhythm or brutalist design aesthetics.
- **wipe**: Animate CSS clip-path inset values from 0% to reveal underlying content. | timing: duration 0.5s, easing power2.out, delay 0s | use: To cleanly reveal text blocks, images, or scene transitions.
- **text pop**: Animate text container scale from 0 to 1 with an elastic or back out ease. | timing: duration 0.4s, easing easeOutBack, delay 0.1s | use: To highlight key words and draw immediate viewer attention.
- **parallax scroll**: Bind CSS transform translateY to window scroll progress with varying multiplier coefficients. | timing: duration 1.0s, easing linear, delay 0s | use: To create immersive storytelling as the user scrolls down a page.
- **slow-mo ramp**: Interpolate time scale or animation playback speed gradually from fast to slow using power easing. | timing: duration 1.5s, easing power4.inOut, delay 0s | use: To dramatize fast action sequences right before a key reveal.
- **paper slide**: Translate stacked DOM elements horizontally or vertically with slight overlapping delays. | timing: duration 0.6s, easing power2.out, delay 0.05s | use: To mimic physical paper card shuffling or UI slide decks.
- **slide up**: Animate element translateY from 100% to 0% with opacity fading from 0 to 1. | timing: duration 0.5s, easing power2.out, delay 0.1s | use: To cleanly introduce headings, cards, or footer elements.
- **particle flow**: Animate multiple small DOM or SVG elements along randomized paths using GSAP quickTo. | timing: duration 2.0s, easing linear, delay 0s | use: To add ambient background motion and dynamic particle energy.
- **glow pulse**: Animate box-shadow blur radius and opacity back and forth in an infinite repeating loop. | timing: duration 1.2s, easing power1.inOut, delay 0s | use: To draw focus to interactive call-to-action buttons or active states.
