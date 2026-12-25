# Style bible (auto)
149 reels with per-reel notes, 199 recipes, 1327 script lines read.

## Rules
- Use 4-6 hue multi-colour palettes: #2c3e50/#e74c3c/#ffffff/#3498db, #1A162B/#F39C12/#FFFFFF/#E74C3C, or #111111/#4285F4/#FFFFFF/#EA4335.
- Apply zoom punch, whip pan, and parallax as primary motion vocabulary.
- Keep motion transitions snappy with fast easing under 0.5 seconds.
- Animate kinetic text with centered pop-in words flashing on beats.
- Deliver high-retention hooks within the first 2 seconds of playback.
- Structure scripts around hook, problem, proof, payoff, and loop.
- Limit script lines to 3-8 words for optimal readability.
- Maintain a rapid cut rhythm averaging one transition per 1.5 seconds.
- Layer heavy bass drops or comedic pop SFX with light background audio.
- Use punchy, high-energy voice delivery or clean vocal tracks with reverb.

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
- **Zoom Punch**: Animate scale from 1.3 to 1 using GSAP with a container div. | timing: 0.3s, power2.out, delay 0s | use: Emphasizing sudden shifts
- **Whip Pan**: Animate x position rapidly across screen using GSAP. | timing: 0.4s, power2.inOut, delay 0s | use: Transitioning between scenes
- **Hard Cut**: Toggle CSS display property instantly without transition. | timing: 0.0s, linear, delay 0s | use: Fast rhythmic cuts
- **Parallax Slide**: Translate background and foreground at different speeds via GSAP. | timing: 0.8s, power2.out, delay 0.1s | use: Adding spatial depth
- **Bounce Pop**: Animate scale from 0 to 1 using GSAP back easing. | timing: 0.5s, back.out(1.7), delay 0.2s | use: Highlighting key elements
- **Text Pop**: Scale text element from zero with elastic GSAP easing. | timing: 0.4s, elastic.out, delay 0s | use: Catching reader attention
- **Wipe Transition**: Animate CSS clip-path polygon property across the element. | timing: 0.5s, power3.inOut, delay 0s | use: Revealing new content
- **Slow-mo Ramp**: Tween playback rate or animation duration smoothly with GSAP. | timing: 1.5s, power1.inOut, delay 0s | use: Dramatic moments
- **Glow Pulse**: Animate CSS box-shadow blur radius up and down. | timing: 0.6s, ease-out, delay 0s | use: Drawing focus to buttons
- **Slide Up**: Animate translateY from 50px to 0px using GSAP. | timing: 0.4s, power2.out, delay 0.1s | use: Bringing in subtitles
- **Speed Ramp**: Sequence multiple quick timeline steps shortening in duration. | timing: 1.0s, linear, delay 0s | use: Accelerating action sequences
- **Morph Shape**: Animate SVG path data attributes smoothly using GSAP. | timing: 0.7s, power2.inOut, delay 0s | use: Abstract visual transitions
- **Isometric Pan**: Rotate and translate isometric container divs using GSAP. | timing: 1.2s, power4.inOut, delay 0s | use: Showcasing 3D product layouts
- **Particle Flow**: Animate multiple small HTML dots along staggered GSAP paths. | timing: 2.0s, linear, delay 0.5s | use: Ambient background motion
