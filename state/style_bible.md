# Style bible (auto)
121 reels with per-reel notes, 155 recipes, 1242 script lines read.

## Rules
- Never use blue-only palettes; apply multi-colour schemes such as ref-0KdXL8zvEHM (#1A162B, #F39C12, #FFFFFF, #E74C3C, #2ECC71, #34495E), ref-3VMOZK0uzzg (#111111, #4285F4, #FFFFFF, #EA4335, #FBBC05, #34A853), or ref-fDSs
- Execute high-impact motion vocabulary emphasizing zoom punches (frequency: 83), whip pans (frequency: 24), and parallax layers to maintain relentless visual momentum.
- Apply snappy kinetic text with heavy black strokes, centering words or slamming them onto the screen one by one using bounce and scale-up effects.
- Structure every script strictly using the hook > problem > proof > payoff > loop framework to guarantee maximum viewer retention and looping behavior.
- Hook the viewer within the first 2 seconds using immediate visual text cards, explosive rocket/engine takeoffs, or high-stakes drama.
- Keep script line lengths short and punchy (averaging 4 to 8 words per line) for rapid, effortless reading comprehension.
- Maintain a relentless cut rhythm and pacing, shifting scenes every 1 to 2 seconds via hard cuts, whips, or zoom punches.
- Integrate dynamic audio landscapes combining subtle low-fi background hums, rhythmic pops per word, and heavy bass drops on reveals.
- Deliver voiceovers with an urgent, authoritative tone, matching the investigative case file or high-tech explainer aesthetic.
- Build continuous engagement by ending the video with a seamless open loop or call-to-action that triggers replay value.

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
- **Zoom Punch**: Animate scale from 1.3 to 1 using GSAP with transformOrigin center on an image or text container. | timing: duration 0.3s, power2.out, delay 0s | use: To instantly grab attention at the start of a hook or emphasize a key metric.
- **Whip Pan**: Translate X position rapidly from offscreen left to 0 using GSAP with a motion blur filter layer. | timing: duration 0.4s, power2.inOut, delay 0s | use: To transition quickly between distinct scenes or product features.
- **Parallax Slide**: Move background and foreground elements at staggered speeds along the X-axis using GSAP timeline tweens. | timing: duration 0.8s, power2.out, delay 0.1s | use: To create spatial depth and a cinematic feel in flat graphic layouts.
- **Bounce Pop**: Scale up an element from 0 to 1 with an overshoot effect using GSAP back.out easing. | timing: duration 0.5s, back.out(1.7), delay 0.2s | use: To highlight UI cards, badges, or call-to-action buttons playfully.
- **Morph Shape**: Interpolate SVG path data d-attributes smoothly using the GSAP MorphSVG plugin. | timing: duration 0.6s, power3.inOut, delay 0s | use: To fluidly transform icons or logos into new graphical states.
- **Text Slam**: Drop text words onto the screen from high Y positions with a heavy scale drop using GSAP. | timing: duration 0.35s, easeOutBack, delay 0.05s | use: For aggressive, high-impact kinetic typography in short-form ads.
- **Slow-Mo Ramp**: Transition a timeline progress speed from fast to very slow using GSAP timeScale interpolation. | timing: duration 1.2s, power1.inOut, delay 0s | use: To build anticipation before revealing a crucial data point or transformation.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity back and forth using GSAP repeating yoyo tweens. | timing: duration 0.6s, power2.inOut, delay 0s | use: To draw focus to interactive elements or highlights in dark-mode UI.
- **Typewriter Reveal**: Clip the width of a text container from 0% to 100% using a CSS mask or GSAP width tween. | timing: duration 0.9s, linear, delay 0.1s | use: To cleanly introduce definitions, quotes, or conversational dialogue.
- **Slide Wipe**: Translate a solid colored pseudo-element across the screen to reveal underlying content underneath. | timing: duration 0.5s, power2.inOut, delay 0s | use: To create clean, geometric section transitions in explainer reels.
- **Particle Flow**: Animate multiple small HTML/SVG dots along random bezier curves using GSAP MotionPathPlugin. | timing: duration 1.5s, power2.out, delay 0.2s | use: To add ambient background energy and polish to tech or abstract visuals.
- **Isometric Pan**: Rotate and translate an isometric container group simultaneously along X and Y axes using GSAP. | timing: duration 1.0s, power2.inOut, delay 0s | use: To showcase 3D architectural or software dashboard layouts dynamically.
- **Elastic Scale**: Scale elements up with a springy overshoot effect using GSAP elastic.out easing. | timing: duration 0.8s, elastic.out, delay 0s | use: To give UI elements a bouncy, tactile, high-feedback personality.
- **Hard Cut Sequence**: Toggle CSS display visibility on timeline intervals matching exact beats or cut timestamps. | timing: duration 0.1s, linear, delay aligned to beat | use: To match rapid-fire music beats and maintain high viewer retention.
