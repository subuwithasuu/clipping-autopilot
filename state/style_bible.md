# Style bible (auto)
114 reels with per-reel notes, 145 recipes, 1130 script lines read.

## Rules
- Use vibrant multi-color palettes drawn from the study references, such as `#1A162B` (dark base), `#F39C12` (amber), `#FFFFFF` (white), `#E74C3C` (red), `#2ECC71` (green), and `#34495E` (slate); or `#121216` (night), `#00
- Apply high-impact motion vocabulary dominated by 'zoom punch' (83 uses), 'whip pan' (24 uses), 'parallax' (22 uses), 'bounce' (14 uses), and 'morph' (13 uses) to maintain hyper-engaging visual momentum.
- Execute kinetic text with word-by-word bounce or heavy black stroke pop-ins, sizing each line compactly with max 4-7 words per caption card to maximize reading speed.
- Structure every script using the 'hook > problem > proof > payoff > loop' or 'hook > problem > mechanism > proof > payoff' formula, delivering the hook in the first 2 seconds and opening a narrative loop instantly.
- Maintain a relentless cut rhythm and pacing of 0.8 to 1.5 seconds per visual state, driven by frequent zoom punches, hard cuts, and slide transitions.
- Layer sound design with crisp text pop SFX on every word appearance, paired with a low background hum, ambient lo-fi track, or a strategic bass drop on key reveals.
- Deliver voiceover lines with high-energy, punchy cadence, keeping individual script lines under 8 words for rapid cognitive processing.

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
- **Zoom Punch**: Animate scale from 1.3 to 1 using GSAP with a transform-origin set to center. | timing: duration 0.3s, easing power2.out, delay 0s | use: To emphasize a key focal point or start a new scene with high impact.
- **Whip Pan**: Translate element X from 100% to 0% rapidly with matching motion blur filter. | timing: duration 0.4s, easing power2.inOut, delay 0s | use: To transition quickly between two adjacent panels or scenes horizontally.
- **Parallax Layering**: Move background and foreground elements at varying translate speeds relative to scroll or mouse. | timing: duration 1.2s, easing linear, delay 0s | use: To create immediate depth and immersive spatial dimension in flat motion graphics.
- **Elastic Bounce**: Animate scale or translateY using GSAP back.out(1.7) easing to overshoot and settle. | timing: duration 0.6s, easing back.out(1.7), delay 0.1s | use: To make UI elements, icons, or badges feel playful, tactile, and energetic.
- **Morph Shape**: Interpolate SVG path data smoothly using GSAP MorphSVG plugin. | timing: duration 0.8s, easing power3.inOut, delay 0s | use: To transform icons or abstract shapes fluidly into new graphical representations.
- **Hard Cut**: Toggle element opacity or display instantly without transition frames in CSS. | timing: duration 0.0s, easing linear, delay 0s | use: To match rapid beat drops, aggressive cuts, or fast-paced rhythmic editing.
- **Dynamic Wipe**: Animate CSS clip-path inset or polygon property from full cover to revealed. | timing: duration 0.5s, easing power2.out, delay 0s | use: To reveal typography, images, or interface sections cleanly across an axis.
- **Text Scale Pop**: Scale text span elements from 0 to 1 with a heavy black stroke and back.out easing. | timing: duration 0.4s, easing easeOutBack, delay 0.2s | use: To highlight key hook words in kinetic captions for viral short-form videos.
- **Speed Ramp**: Transition timeline timeScale dynamically from slow to fast using GSAP ticker. | timing: duration 1.5s, easing power1.inOut, delay 0s | use: To build dramatic anticipation before accelerating into fast-paced action sequences.
- **Particle Flow**: Emit and animate small SVG circles or HTML dots along a bezier path with random opacity. | timing: duration 2.0s, easing linear, delay 0s | use: To add ambient motion, magic, or data-stream visuals in the background.
- **Glow Pulse**: Animate CSS filter drop-shadow and element box-shadow intensity up and down infinitely. | timing: duration 1.0s, easing power2.inOut, delay 0s | use: To draw user attention to interactive buttons, highlights, or neon UI accents.
- **Typewriter Reveal**: Animate CSS width or character count incrementally with a blinking cursor element. | timing: duration 1.2s, easing linear, delay 0.1s | use: To present code snippets, terminal logs, or storytelling narrative lines naturally.
- **Isometric Slide**: Translate isometric 3D grid elements along their diagonal axis with fade-in. | timing: duration 0.7s, easing power4.inOut, delay 0s | use: To present architectural layouts, dashboards, or tech stack infographics stylishly.
- **Fade Layer**: Animate element opacity from 0 to 1 using standard requestAnimationFrame. | timing: duration 0.3s, easing power2.out, delay 0s | use: To smoothly introduce background elements or subtitles without visual clutter.
