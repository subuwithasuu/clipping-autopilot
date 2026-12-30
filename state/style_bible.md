# Style bible (auto)
163 reels with per-reel notes, 213 recipes, 1373 script lines read.

## Rules
- Maintain vibrant multi-colour palettes using at least 4 distinct hue families across dark backgrounds; apply specific hex combinations such as ['#2c3e50', '#e74c3c', '#ffffff', '#3498db', '#f1c40f'], ['#111111', '#4285F4
- Execute rapid high-impact camera transitions using zoom punches (under 0.3s duration), whip pans, and hard cuts to maintain maximum viewer retention.
- Animate kinetic text with centered pop-ins, individual word scaling on spoken beats, or placement inside high-contrast rectangular banners backed by drop shadows.
- Structure scripts to deliver a disruptive hook within the first 2 seconds, followed by a clear problem-mechanism-proof arc, and end with an open loop or satisfying payoff.
- Keep individual script lines under 8 words to match fast-paced reading cadences and synchronized visual cuts.
- Build cutting rhythms that match heavy bass drops or sharp metallic SFX on every visual impact, pop, or transition.
- Incorporate dynamic motion primitives including parallax scrolling, bounce effects, scale pops, and smooth slide-ups with snappy exponential easing.
- Pair clean vocal tracks featuring light room reverb with synchronized heavy percussion, low-frequency drones, or sharp sound effects (whooshes, thuds).
- Ensure video hooks instantly introduce psychological tension, curiosity gaps, comparative archetypes, or numbered listicle headers.
- Retain strict faceless formats driven entirely by motion graphics, AI character stories, dynamic typography, and high-contrast abstract shape animation.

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
- (106) zoom punch
- (29) whip pan
- (27) hard cut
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
- **Zoom Punch**: Animate scale from 1.15 to 1 using GSAP with a transform-origin set to center. | timing: 0.3s, power2.out, delay 0s | use: Emphasizing a sudden point or shock value in the visual narrative.
- **Whip Pan**: Rapid horizontal translation using GSAP x percent from 100 to 0 combined with motion blur filter. | timing: 0.4s, power2.inOut, delay 0s | use: Transitioning quickly between two distinct scenes or subjects.
- **Parallax Scroll**: Bind multi-layer absolute positioned DOM elements to GSAP ScrollTrigger with varying scroll speeds. | timing: 1.5s, power1.inOut, delay 0s | use: Creating depth and dimensional immersion in long-form vertical content.
- **Bounce Pop**: Scale element from 0 to 1 using GSAP scale property with an overshoot back easing function. | timing: 0.5s, back.out(1.7), delay 0.1s | use: Highlighting key callouts, badges, or sticker graphics.
- **Hard Cut**: Toggle element display or visibility state instantly via GSAP set or immediate CSS class swap. | timing: 0.0s, linear, delay 0s | use: Aligning precise visual changes strictly to hard beat drops.
- **Slow-Mo Ramp**: Animate playback rate or CSS transition duration dynamically using a GSAP timeline with custom tweens. | timing: 2.0s, power3.inOut, delay 0.5s | use: Dramatizing action shots or revealing intricate product details.
- **Morph Shape**: Transition SVG path data attributes smoothly using GSAP MorphSVG plugin. | timing: 0.8s, power2.inOut, delay 0.2s | use: Transforming UI icons or abstract shapes into new graphical states.
- **Text Pop-In**: Animate individual split-text spans opacity from 0 to 1 and y from 20 to 0 using GSAP stagger. | timing: 0.4s, back.out, delay 0.05s | use: Displaying kinetic captions that sync directly with spoken dialogue.
- **Glow Pulse**: Animate CSS box-shadow spread and blur radius back and forth using a repeating GSAP timeline. | timing: 1.2s, power2.inOut, delay 0s | use: Drawing immediate viewer focus to interactive elements or CTAs.
- **Paper Slide**: Slide clip-path polygon or CSS mask-image across the element using GSAP x/y translation. | timing: 0.6s, power2.out, delay 0s | use: Revealing text or background imagery like a physical sliding card.
- **Particle Flow**: Animate canvas-rendered particle coordinates or DOM dots along a bezier path using GSAP. | timing: 3.0s, linear, delay 0s | use: Adding ambient background motion and dynamic texture to reels.
- **Isometric Pan**: Animate CSS 3D rotateX and rotateY properties along with translation on an isometric container. | timing: 1.5s, power2.inOut, delay 0s | use: Presenting architectural layouts or 3D UI showcases stylishly.
- **Typewriter Reveal**: Animate CSS width or characters length from 0 to 100% using GSAP steps or ticker. | timing: 1.0s, linear, delay 0.2s | use: Simulating live typing for quotes, code snippets, or headlines.
- **Elastic Scale**: Scale element dimensions up and down using GSAP with an elastic easing function for springiness. | timing: 0.9s, elastic.out, delay 0s | use: Injecting playful, bouncy energy into cartoon or youth-oriented reels.
