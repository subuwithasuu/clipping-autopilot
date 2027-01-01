# Style bible (auto)
173 reels with per-reel notes, 223 recipes, 1410 script lines read.

## Rules
- Use multi-colour palettes: [#2c3e50,#e74c3c,#ffffff], [#1a1a1a,#ffcc00,#ffffff], [#E8F0F2,#FF4B6C,#6C5CE7].
- Analyse motion vocabulary: apply zoom punch, whip pan, and parallax.
- Animate motion entries under 0.3s with snappy exponential easing.
- Render kinetic text as centered pop-in words flashing on every beat.
- Write hooks delivering a bold problem statement in under 2 seconds.
- Keep script line lengths under 8 words for optimal mobile readability.
- Structure scripts with hook, mechanism, proof, payoff, and open loop.
- Cut every 1.5 to 2.5 seconds to maintain high viewer retention.
- Sync heavy bass drops and sharp metallic hits with key visual impacts.
- Deliver voiceovers with clean vocal tracks and light room reverb.

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-BToLT3KyUEY: #8B4513 #FFD700 #FFFFFF #1E90FF #32CD32 #FF4500
- ref-C1KbBLx6u-4: #E8F0F2 #FF4B6C #FFFFFF #6C5CE7 #FDCB6E #00CEC9
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3

## Motion vocabulary
- (115) zoom punch
- (31) whip pan
- (29) hard cut
- (27) parallax
- (20) bounce
- (13) morph
- (12) text pop
- (10) wipe
- (8) scale pop
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.15 to 1 using GSAP with transformOrigin center on a container div. | timing: 0.2s, power2.out, delay 0s | use: Emphasizing sudden shifts, hooks, or focal points.
- **Whip Pan**: Translate element X from offset value to 0 using CSS transforms driven by GSAP timeline. | timing: 0.3s, power2.inOut, delay 0s | use: Transitioning quickly between distinct visual subjects.
- **Hard Cut**: Instantly toggle CSS display or visibility properties at exact timeline timestamps without interpolation. | timing: 0.0s, linear, delay 0s | use: Syncing rapid dialogue beats or high-energy rhythmic cuts.
- **Parallax Layering**: Move foreground and background elements at differential distances using mouse or scroll coordinates via GSAP. | timing: 0.8s, power1.inOut, delay 0s | use: Adding depth and dimension to flat graphic compositions.
- **Elastic Bounce**: Animate scale or position properties using GSAP back or elastic easing functions on container elements. | timing: 0.5s, back.out(1.7), delay 0.1s | use: Creating playful, bouncy UI interactions or celebratory reveals.
- **Morph Shape**: Interpolate SVG path data attributes smoothly using the GSAP MorphSVG plugin. | timing: 0.6s, power3.inOut, delay 0s | use: Transforming icons or graphical shapes seamlessly into one another.
- **Text Pop**: Scale text elements from 0 to 1 with an overshoot easing curve applied via GSAP. | timing: 0.3s, back.out, delay 0s | use: Highlighting key subtitles, punchlines, or important keywords.
- **Wipe Transition**: Animate a CSS clip-path polygon or width property across the target element container. | timing: 0.4s, power2.inOut, delay 0s | use: Revealing scenes or text blocks cleanly from left to right.
- **Scale Pop**: Animate element scale property from 0.8 to 1 with a snappy ease-out curve. | timing: 0.25s, easeOutBack, delay 0s | use: Drawing quick user attention to secondary badges or icons.
- **Parallax Scroll**: Bind vertical container translation directly to window scroll progress using GSAP ScrollTrigger. | timing: 1.0s, linear, delay 0s | use: Creating immersive, depth-driven storytelling web pages.
- **Slide Up**: Animate element Y translation from positive viewport height offset to 0 using GSAP. | timing: 0.4s, power2.out, delay 0.1s | use: Bringing in modal windows, headers, or lower-third graphics.
- **Slow-Mo Ramp**: Gradually transition timeline timeScale from fast to slow using GSAP global timeline controls. | timing: 1.5s, power2.inOut, delay 0s | use: Dramatizing high-impact action sequences or emotional moments.
- **Glow Pulse**: Animate CSS box-shadow blur and spread radii infinitely using a yoyo GSAP timeline. | timing: 0.8s, easeInOutQuad, delay 0s | use: Drawing focus to active states, buttons, or glowing graphic accents.
- **Particle Flow**: Animate multiple small absolute-positioned SVG dots along randomized bezier curves using GSAP. | timing: 2.0s, linear, delay 0s | use: Adding ambient background energy, magic, or dynamic motion texture.
