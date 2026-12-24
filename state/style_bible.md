# Style bible (auto)
149 reels with per-reel notes, 199 recipes, 1327 script lines read.

## Rules
- Use high-contrast multicolour palettes with at least 4 distinct hue families, such as: Neo-Neon (`#121216`, `#00E5FF`, `#FFFFFF`, `#FF1744`, `#FFEA00`, `#9C27B0`), Retro Pop (`#2D1B4E`, `#FFD700`, `#FFFFFF`, `#FF0000`, `
- Apply high-impact motion vocabulary emphasizing rapid spatial shifts: use 'zoom punch' (95 occurrences) for primary beat hits, 'whip pan' (25) for horizontal transitions, and 'parallax' (22) for depth separation with sna
- Animate kinetic text with centered pop-in words flashing on every beat, word-by-word highlight pops, or individual scaling as spoken, synchronized precisely to primary audio transients.
- Structure every script using the loop-retention arc: hook in the first 2 seconds with a high-stakes question or absurd premise, followed by problem, proof, payoff, and an invisible loop.
- Keep script lines between 3 to 9 words per line to ensure high readability and rapid reading speeds on vertical screens.
- Maintain a relentless cut rhythm with a new visual asset, camera move, or motion-graphics transition every 0.8 to 1.5 seconds.
- Layer sound design with heavy bass drops synchronized directly to visual impacts, paired with crisp vocal tracks featuring subtle room reverb.
- Deliver voiceovers with high-energy urgency, authoritative pacing, and direct second-person address ('you') to immediately capture attention in the hook.
- Integrate mixed-media textures—such as 3D warehouse maps, tactile paper flips, and 1950s archival stamps—to break visual monotony and boost retention.
- Ensure every reel ends with an open loop or seamless narrative bridge that flows back into the first script line without a hard stop.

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
- (95) zoom punch
- (25) whip pan
- (24) hard cut
- (22) parallax
- (15) bounce
- (13) morph
- (11) text pop
- (10) wipe
- (7) parallax scroll
- (6) slide up
- (6) slow-mo ramp
- (6) scale pop

## Technique catalogue
- **Zoom Punch**: Animate scale from 1.2 to 1 using GSAP with a transformOrigin centered on the element. | timing: duration 0.3s, easing power2.out, delay 0.0s | use: Emphasizing a key point, transition, or focal shift to grab viewer attention instantly.
- **Whip Pan**: Translate the container horizontally using GSAP x percent from 100 to 0 combined with a slight motion blur filter. | timing: duration 0.4s, easing power2.inOut, delay 0.0s | use: Transitioning quickly between distinct scenes or subjects horizontally.
- **Hard Cut**: Instantly toggle CSS display or opacity properties without transition interpolation using GSAP set(). | timing: duration 0.0s, easing linear, delay 0.0s | use: Creating rapid, high-energy pacing aligned with fast beats or sudden reveals.
- **Parallax Scroll**: Translate background and foreground elements at differential speeds relative to scroll or container movement via GSAP scrub. | timing: duration 1.0s, easing power1.inOut, delay 0.0s | use: Adding depth and dimensional immersion to flat 2D motion graphics.
- **Bounce**: Animate scale or vertical translation using GSAP with an overshoot easing function. | timing: duration 0.6s, easing back.out(1.7), delay 0.1s | use: Introducing playful, dynamic UI elements, icons, or badges.
- **Morph**: Interpolate SVG path data smoothly between two shapes using the GSAP MorphSVG plugin. | timing: duration 0.8s, easing power3.inOut, delay 0.0s | use: Transforming logos, icons, or graphic shapes seamlessly into new forms.
- **Text Pop**: Animate text span scale from 0 to 1 with an elastic or back easing curve. | timing: duration 0.4s, easing easeOutBack, delay 0.05s | use: Highlighting key keywords or kinetic typography bursts on beats.
- **Wipe**: Animate a CSS clip-path inset or width property from 0% to 100% to reveal underlying content. | timing: duration 0.5s, easing power2.inOut, delay 0.0s | use: Revealing text lines, image cards, or UI panels cleanly from left to right.
- **Slide Up**: Translate elements vertically from a positive pixel offset to 0 while fading opacity from 0 to 1. | timing: duration 0.5s, easing power2.out, delay 0.2s | use: Bringing in secondary titles, subtitles, or list items from the bottom.
- **Slow-Mo Ramp**: Gradually decelerate the timeScale or animation progress of a continuous GSAP timeline. | timing: duration 1.5s, easing easeInOutQuad, delay 0.0s | use: Dramatic emphasis on a specific action, product reveal, or climax.
- **Scale Pop**: Quickly scale an element from 0.8 to 1.1 then settle back to 1 using keyframe-like GSAP tweens. | timing: duration 0.35s, easing elastic.out, delay 0.0s | use: Making buttons, notification badges, or stats pop with tactile energy.
- **Paper Slide**: Translate layered DOM elements sequentially from off-screen with slight overlapping delays. | timing: duration 0.6s, easing power2.out, delay 0.1s | use: Simulating physical card decks, magazine spreads, or ui mockups sliding in.
- **Fade**: Animate CSS opacity property from 0 to 1 using standard GSAP opacity tween. | timing: duration 0.4s, easing linear, delay 0.0s | use: Subtle background transitions, ambient text entries, or soft scene changes.
- **Glow Pulse**: Loop animation of CSS filter drop-shadow or box-shadow blur radius and opacity using GSAP repeat. | timing: duration 1.2s, easing power2.inOut, delay 0.0s | use: Drawing user focus to call-to-action elements or glowing neon graphical accents.
