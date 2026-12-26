# Style bible (auto)
155 reels with per-reel notes, 205 recipes, 1346 script lines read.

## Rules
- Use high-contrast multi-color palettes across at least 4 hue families; never use blue-only schemes (e.g., Recipe 1: #1A162B, #F39C12, #FFFFFF, #E74C3C, #2ECC71; Recipe 2: #111111, #F5A623, #FFFFFF, #E74C3C, #3498DB; Reci
- Open every reel with a high-impact zoom punch or whip pan within the first 0 to 2 seconds to instantly hook viewer attention.
- Apply rapid kinetic text animations where words scale up individually or flash on every beat with heavy black outlines or drop shadows.
- Limit individual script lines to 3 to 8 words maximum to maintain ultra-fast readability and high visual retention.
- Structure all scripts following the hook > problem > proof > payoff > loop framework to guarantee high completion rates and seamless looping.
- Alternate cutting rhythm every 1 to 2 seconds using hard cuts, parallax slides, and scale pops to prevent viewer drop-off.
- Synchronize heavy audio elements like phonk bass drops or sharp metal sword clanging directly with visual impacts and screen transitions.
- Employ mixed-media aesthetics combining tactile paper textures, 2D vector cutouts, and archival graphics for dynamic visual contrast.
- Maintain an aggressive motion vocabulary featuring bounce, morph, and slide-up effects set to snappy, non-linear easing curves.
- Design payoff loops that seamlessly transition the final frame back into the first second to artificially inflate view counts.

## Multi-colour palettes (most hue families first)
- ref-WyFxSq21vrE: #2c3e50 #e74c3c #ffffff #3498db #f1c40f #27ae60
- ref-0KdXL8zvEHM: #1A162B #F39C12 #FFFFFF #E74C3C #2ECC71 #34495E
- ref-3VMOZK0uzzg: #111111 #4285F4 #FFFFFF #EA4335 #FBBC05 #34A853
- ref-63gtrsGQRzU: #1a1a1a #ffcc00 #ffffff #d92b2b #2b5cd9 #2bd965
- ref-DeOCrrTqbw6: #212529 #4285F4 #FFFFFF #34A853 #EA4335 #FBBC05
- ref-DecOLvTsuFH: #111111 #F5A623 #FFFFFF #E74C3C #3498DB #2ECC71
- ref-Df7XLnBjv7C: #000000 #FF00FF #FFFFFF #FF0000 #4CAF50 #2196F3
- ref-DgSLa9rh9Y3: #2D1B4E #FFD700 #FFFFFF #FF0000 #00FFFF

## Motion vocabulary
- (100) zoom punch
- (28) whip pan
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
- **Zoom Punch**: Scale element from 1.2 to 1 using GSAP with transformOrigin set to center. | timing: duration 0.3s, power2.out, delay 0s | use: Emphasizing sudden shifts or focal points in viral reels.
- **Whip Pan**: Translate container horizontally or vertically rapidly with a motion blur filter layer. | timing: duration 0.4s, power2.inOut, delay 0s | use: Transitioning quickly between different scenes or subjects.
- **Hard Cut**: Instantly toggle CSS display or opacity properties without transition interpolation. | timing: duration 0s, linear, delay 0s | use: Creating abrupt, high-energy beat drops or rapid scene sequences.
- **Parallax Scroll**: Move background and foreground elements at varying translate speeds relative to scroll/timeline. | timing: duration 1.5s, power1.inOut, delay 0s | use: Adding depth and dimension to flat graphic compositions.
- **Bounce Pop**: Scale element from 0 to 1 using back.out easing for overshoot elastic effect. | timing: duration 0.5s, back.out(1.7), delay 0.1s | use: Making text, icons, or UI elements feel playful and tactile.
- **Morph Shape**: Interpolate SVG path data smoothly between two distinct shapes using GSAP MorphSVG. | timing: duration 0.8s, power3.inOut, delay 0s | use: Seamlessly transforming logos or graphic assets into new forms.
- **Text Pop**: Scale text from 0.8 to 1 with concurrent fade-in using GSAP opacity and scale. | timing: duration 0.25s, easeOutBack, delay 0.05s | use: Highlighting key spoken words or bullet points on beat.
- **Wipe Reveal**: Animate a CSS clip-path inset or width property across the target element. | timing: duration 0.6s, power2.out, delay 0s | use: Unveiling new sections, headlines, or image cards cleanly.
- **Slow-Mo Ramp**: Gradually decrease timeline timeScale from fast to slow for dramatic deceleration. | timing: duration 1.2s, power2.inOut, delay 0s | use: Focusing viewer attention on a critical product feature or reveal.
- **Glow Pulse**: Animate CSS box-shadow blur radius and opacity back and forth in a loop. | timing: duration 1.0s, easeInOutQuad, delay 0s | use: Drawing attention to interactive call-to-actions or glowing accents.
- **Slide Up**: Translate element upward from off-screen using yPercent offset with fade-in. | timing: duration 0.5s, power2.out, delay 0.2s | use: Introducing titles, captions, or lower-thirds smoothly.
- **Elastic Snap**: Scale or translate element using elastic easing to create springy oscillations. | timing: duration 0.7s, elastic.out, delay 0s | use: Adding bouncy, energetic feedback to button clicks or card entries.
- **Paper Slide**: Translate element horizontally with a subtle rotation tilt to mimic sliding paper. | timing: duration 0.5s, power2.out, delay 0.1s | use: Flipping through cards, notes, or UI mockups dynamically.
- **Typewriter Text**: Animate CSS width or character count incrementally with a blinking cursor effect. | timing: duration 1.5s, linear, delay 0s | use: Displaying code snippets, quotes, or conversational dialogue.
