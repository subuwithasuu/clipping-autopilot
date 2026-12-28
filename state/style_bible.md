# Style bible (auto)
156 reels with per-reel notes, 206 recipes, 1349 script lines read.

## Rules

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF
- ref-H6hyrQUXMkU: #121216 #00E5FF #FFFFFF #FF1744 #FFEA00 #9C27B0

## Motion vocabulary
- (100) zoom punch
- (29) whip pan
- (25) hard cut
- (23) parallax
- (17) bounce
- (13) morph
- (11) text pop
- (10) wipe
- (7) scale pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.2 to 1 on an image or container using GSAP with a transform origin at center. | timing: duration 0.3s, power2.out, delay 0s | use: To immediately capture attention at the start of a reel or emphasize a key moment.
- **Whip Pan**: Translate container x-axis rapidly from offscreen left to 0 using GSAP with motion blur overlay. | timing: duration 0.4s, power2.inOut, delay 0s | use: When transitioning quickly between two distinct scenes or subjects.
- **Hard Cut**: Instantly toggle CSS display or opacity between elements without transitional interpolation. | timing: duration 0s, linear, delay 0s | use: For rapid-fire pacing aligned strictly to fast beat drops.
- **Parallax Scroll**: Move background and foreground layers at differential vertical speeds using scroll or timed GSAP y-translations. | timing: duration 1.5s, power1.inOut, delay 0s | use: To add depth and immersive dimension to flat graphic compositions.
- **Bounce**: Animate element translateY using GSAP with overshoot easing for a springy physical reaction. | timing: duration 0.5s, back.out(1.7), delay 0s | use: To inject playful energy when an icon or badge lands on screen.
- **Morph**: Interpolate SVG path data between two distinct shapes smoothly using GSAP MorphSVG plugin. | timing: duration 0.8s, power3.inOut, delay 0s | use: To seamlessly transform an abstract logo or icon into a new UI element.
- **Text Pop**: Scale text elements from 0 to 1 with an elastic overshoot curve using GSAP. | timing: duration 0.4s, elastic.out, delay 0.1s | use: To make key hook words jump out aggressively to the viewer.
- **Wipe**: Animate a CSS clip-path inset or width from 0% to 100% across the target element. | timing: duration 0.6s, power2.out, delay 0s | use: To reveal text blocks or UI cards cleanly from left to right.
- **Scale Pop**: Quickly expand element scale from 0.8 to 1.1 then settle back to 1 using GSAP keyframes. | timing: duration 0.3s, easeOutBack, delay 0s | use: To accent periodic beat drops in fast-paced kinetic typography.
- **Slide Up**: Translate element y-axis from 50px below with simultaneous fade-in of opacity using GSAP. | timing: duration 0.5s, power2.out, delay 0.2s | use: To introduce secondary subtitle lines cleanly from the lower third.
- **Slow-Mo Ramp**: Gradually decelerate timeline timeScale from high speed to a crawling cinematic pace. | timing: duration 2.0s, power4.inOut, delay 0s | use: To dramatize a key visual revelation or punchline in the video.
- **Glow Pulse**: Cycle CSS filter drop-shadow blur and intensity up and down infinitely via GSAP repeat yoyo. | timing: duration 1.0s, power2.inOut, delay 0s | use: To make CTA buttons or highlight badges pulsate with energetic light.
- **Isometric Pan**: Rotate and translate an isometric SVG scene along X and Y axes simultaneously using GSAP. | timing: duration 1.2s, power2.inOut, delay 0s | use: To showcase 3D product mockups or data architecture dynamically.
- **Typewriter Text**: Animate the character width or sliced text span steps using GSAP steps() easing function. | timing: duration 1.0s, linear, delay 0s | use: To simulate live code generation or conversational dialogue subtitles.
