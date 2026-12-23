# Video A · «Fin dove arriva l’AI?» — infinite zoom through handmade worlds

**Idea.** A stop-motion film made of felt, wood and paper. The question «Fin dove arriva l’AI?» hangs in the sky while a cat stretches the Moon like a pizza. The camera dives into the Moon, and in every world there is a round thing that opens onto the next one: a lens, a headphone, a lab dish, a washing machine. A little robot who wears the page's logo (the pot lid) as a hat is in every scene: he is the AI. In each world the title tells a TRUE thing AI does today. At the end the robot is alone in front of us; his lid flies off and becomes the logo's lid; «Segui». In his belly porthole you can see the cat and the Moon again: we dive in, and frame 0 comes back. The zoom never stops.

**Feeling:** wonder, warmth, humour, rhythm. It must look like a real animated film by a top stop-motion studio, with a camera that really enters the set, not like "photos with a zoom effect".

## Images (`a-zoom/assets/`)
| key | file | what | round portal (first estimate in the ORIGINAL pixels: 941×1672 for w1, w2, robot; 756×1344 for w3, w4, w5; refine by overlay) |
|---|---|---|---|
| w1 | w1.jpg + w1-depth.png | cat, Moon, robot throwing flour | the Moon: centre (473,562) r 249 |
| w2 | w2.jpg + w2-depth.png | owl, burnt papyri, robot with a brush, Vesuvius | glass of the lens: centre (512,942) r ≈182 |
| w3 | w3.jpg + w3-depth.png | whale with headphones, robot with a microphone, cat in a fishbowl | flat plate of the ear cup, slightly elliptical: centre (471,672) rx ≈64 ry ≈72 |
| w4 | w4.jpg + w4-depth.png | hedgehog scientist, lab dish, robot with a dropper | dish: centre (379,595) outer r ≈243, clean zone r ≈70 |
| w5 | w5.jpg + w5-depth.png | washing machine, grandma bear with espresso, robot with a sock | door glass: centre (378,728) r ≈131 |
| robot | robot.jpg + robot-depth.png | the robot alone on blue paper, waving | belly glass: centre (488,1013) r ≈118 |
Images are 2160 px wide (super-resolved) so that dives stay sharp. They are the owner's final images: treat them with love (no ugly recolouring, no crops that lose a character). Keep every measure (portal circle, framing, pivots, masks) in `a-zoom/worlds.json`. Small retouch needed: in w5 a detergent bottle at the right edge has a fake brand label: blur or repaint it plain.
Extra edits made from the owner's images (robot without the lid, closed eyes, …) appear in `a-zoom/assets/extra/` when ready (check the folder; the owner is making «robot without the lid» right now: until it is there, hide the bald head cleverly or build the patch yourself); use them as local patches (feathered) for blinks and for the lid gag.

## Timeline: 512 frames = 17.067 s, 112.5 BPM, 1 beat = 16 frames, 1 bar = 64 frames
| world | arrives (fills the frame) | title (paper, hanging) |
|---|---|---|
| w1 | f0 | «Fin dove / arriva [l’AI]?» |
| w2 | f64 | «Legge i papiri / [bruciati].» |
| w3 | f128 | «Studia la lingua / delle [balene].» |
| w4 | f192 | «Cerca nuovi / [antibiotici].» |
| w5 | f256 | «Impara i lavori / di [casa].» |
| robot | f320 | «Ogni giorno / più in [là].» until f372, then the logo |
Each world: hold ≈ 46 frames (slow push-in with real parallax, never still), the portal opens on beat 4 (arrival of the next − 16), the dive lasts ≈ 18–20 frames with strong ease and motion blur, and lands on the downbeat with a small overshoot/settle. [word] = keyword in the white box.
Robot section: f320 land, robot waves; f372–384 he looks up, the lid hops off his head, flies up in an arc turning, and at **f384** it lands tilted 16° over «AI» as the logo's lid while «Scopri AI» (real logo, white) is there; **f400** a sign «Segui» (white box, #0F26BD text, ≈120 px) swings down on two threads and stops; f408 subline (≈46–50 px, two lines) «Novità, scoperte / e cose assurde fatte con l’AI.»; f416 and f432 the logo's lid wiggles like a ringing bell; f484 the camera dives into the belly porthole, where w1 (title included) has been visible, small, since the robot appeared; f512 ≡ f0.

## Craft notes
1. **Nested worlds.** Treat it as one continuous camera path (log-scale) through nested similarity transforms: world k+1 lives inside the portal of world k. Two scale curves: the portal rim (near) grows faster than the world behind it (far), like really passing through a hole; the rim must be fully off-screen when the next world has landed. Give the hole thickness (soft inner shadow, rim light). Next worlds are already alive inside the portal, with their title.
2. **Depth.** Use the depth maps for true 2.5D parallax while the camera pushes and sways (iterative inverse warp in the shader, soft depth edges; keep the near/far ratio small enough that nothing tears). Optional: gentle depth-of-field during the dives.
3. **Every portal opens in its own way** (short, ≈ 8–12 frames, readable):
   - Moon: tossed like a pizza, it flips like a coin about the horizontal axis; its other side is the next world.
   - Lens: a focus pull, a glint sweeps the glass, the papyrus melts into water.
   - Headphone: the leather cup swings open like a hatch.
   - Lab dish: the clean circle around the tablet grows and pushes the white dots outward until the dish is clear.
   - Washing machine: the foam spins into a vortex that opens from the centre.
   - Belly porthole: we simply go in.
4. **Life, stop-motion style.** Objects move "on twos/threes" (12–15 poses per second), the camera is smooth. Small, local, believable movements by masks + pivots or warps: stars and clouds swing on their threads, volcano smoke curls, windows flicker, falling flour, blinking eyes (patches), robot's arm, lamp flicker, bubbles, ribbons, spinning drum, steam. A barely visible "boil" is welcome. No rubbery warps, no visible seams.
5. **Titles as part of the set.** Letters look cut from thick white paper and hang from thin threads like the stars in the first image: soft shadow, tiny irregular rotations, paper grain, gentle swing that is settled within half a second. Lines hang from the line above; few threads (about two per word), no clutter. The keyword is a white painted sign with deep-blue letters. Titles belong to their world: they arrive with it (already readable inside the portal) and fly past the camera when we dive.
   w1 has little sky above the Moon: move the image down ≈ 110–130 px and extend the sky and the threads upward so the title gets y ≈ 235–475. Titles are centred on x 540, max 900 px wide, in two lines, y ≈ 235–475 in every world (in w5 mind the little shirt on the left).
6. **Light:** keep the owner's colours; only a gentle common grade so the blues match (#2340FF family), a light vignette, fine film grain.
7. **Loop:** f512 must be pixel-close to f0; w1 inside the belly runs at negative local time.
8. The first frame must work as a poster: cat, Moon, robot, full title.
