# SPEC: «Sotto il coperchio: il tuo nome, servito»
Scopri AI motion Reel, production spec v1 (23/12/2026). Written for the builder. Every number here is a default. Prep replaces it with the value it measures (`prep.json`) wherever this spec says *measured*.

| | |
|---|---|
| Length | **14.000 s**, 420 frames at 30 fps, seamless loop (frame 420 = frame 0) |
| Tempo | **120 BPM**: 1 beat = 0.5 s = 15 frames, 28 beats |
| Frame | 1080×1920, H.264 High, yuv420p, AAC 48 kHz |
| Owner images | **4** (P1–P4) plus 1 optional (P5). Each has a Draw Things fallback |
| Draw Things | 2 textures (steam, puff) plus stand-in plates for the animatic |
| Real brand assets | logo-bianco.png (split into 4 pieces), foto-profilo.png (colour reference) |
| Output folder | `carousels/2026-12-23-reel-motion-scopri/` |
| Publish | **not on 23/12** (the «RAGIONA» giveaway goes out today). Suggested: Sat 26/12 at 20:00 |

**Logline.** The whole set is the brand's blue: a white enamel cloche, the Scopri AI lid made real, works like a magician's cup on a 120 BPM grid. It slams down, rattles and lifts, and each time a name is served on a white plate: «Giulia» in squid-ink pasta, «Bar Sport» in neon, «Nonna Rosa» in icing sugar on a chocolate cake. On the last slam the photograph prints itself into the flat profile-picture world. The lid lifts at the logo's own 16°, «AI» rises from the plate and the real Scopri AI logo assembles. Then the lid stands up as a bell, the dot of the «i» becomes its clapper, and it rings «Segui». Finally it hops twice on «AI» and lands, on the same clack, back on the real plate. A commenter who writes «PROMPT» gets the prompt that serves their own name.

---

## 1. Decision

**Base: pitch 2, «Sotto il coperchio: il tuo nome, servito».** Two of the three judges chose it (growth 65, production 70), and its summed score is the highest (202.5, against 202 for P5 and 194 for P4). It is the only pitch where the content *is* the gift: three personal reveals (a person, a shop, a grandmother) make the viewer think «I want mine», and the DM delivers exactly what was shown. Every payoff is one generated photo, which is what ChatGPT and Gemini do best.

**World: pitch 4's set, a principled merge.** The art judge's winner (70) gives its world, not its content: an all-ultramarine paper set, a white porcelain plate and a **white enamel lid**. That is foto-profilo.png come to life (white lid and «AI» on a blue field, measured #5D74FE → #2E4AFF → #1C34D4, hue 232°). It fixes P2's art weaknesses:
- the dark set with a blue rim light is the look generators fall back on, and the page's Reel covers are all dark, so a blue tile stands out in the grid;
- the end card now continues the shot instead of swapping it, so the photo-to-logo cut and the loop cut are graphic matches (blue to blue, white lid to white lid).

It adds no owner images. P4's paperwork reveals are **not** adopted, because their gift didn't match what the video showed (growth).

**What changed from P2, and why:**
- **The «AI» twist moves into the flat world.** No generated ceramic «AI» letters (O4) and no separate lid PNG (O6). The real logo piece rises out of the "plate line" under the lifted flat lid. The letters can't mismatch the logo because they *are* the logo. Owner images drop from 6 to 4.
- **The comment card is gone.** «PROMPT» appears only as a small kicker line (6.5–9.0 s), in the caption and in the pinned comment. The end belongs to one ask: **Segui**.
- **The photo lid never tilts.** It moves only up and down, with at most a ±1.5° wobble. The 16° tilt is done by the flat logo lid, where a 2D rotation is exact.

**Grafts:**
- From P1: the bell, with the «i» dot as its clapper. Dish swaps only inside the lid's footprint. The screen-print morph.
- From P5: the match-on-action loop (the logo lid hops on «AI» and the cut lands on the clack). Seasonal examples in the caption and the DM. Optional real foley recorded by the owner.
- From P3: Google Sans Flex width and weight axes used as physics. Local fonts with checks. Safe-zone, seam and contact-sheet QA.
- From P4: the logo lid's proportions in the prompt. The final world equals the profile picture. The keyword box that lands like a lid (here, the «Segui» box).

## 2. Must-fix ledger

| Judge | Item | Fix in this spec |
|---|---|---|
| growth | 9 words at frame 0 | Frame 0 shows only «Il tuo [nome], / servito dall’AI.» (5 words). The kicker slot stays empty until 6.5 s, after the second name |
| growth | Two asks overlap | The comment kicker runs 6.5–9.0 s only. The end card is the follow beat alone (bell, «Segui», logo, one line) |
| growth | Generic follow line | Default line A: «Prompt pronti e AI / spiegata semplice». It is concrete and true, taken from the bio, with no promise of how often we post. Line B is the house line «Ogni giorno l’AI che funziona davvero», rendered as reel-b.mp4. The owner chooses. Our own archive shows prompt posts are not weekly, so «ogni settimana» was rejected as untrue |
| growth | Brand tail too long | The comment card is gone. The logo snap takes 0.5 s (≤ 0.75). The tail is 5.0 s of 14 (36%, against 45%), and every beat has a new event: morph, AI rise, lockup, bell, three rings, return, two hops. The Segui card still gets the 3 s the art judge requires. Emergency 12 s cut in Risks |
| growth | Lid and AI shapes vs logo | The lid prompt uses the measured logo proportions (§4). The AI is the real logo piece |
| growth | Glossy ceramic looks plastic | Satin white enamel on steel, a cobalt rim edge, a chip, the plate reflected in its lower band. Any plastic-looking result is rejected |
| growth | DM claim not literally true | DM wording: «È il prompt da cui siamo partiti per le foto del Reel, in italiano» plus «il movimento l’abbiamo animato noi con il codice». Tested on free ChatGPT and Gemini with 3 names before the first DM |
| growth | Draw Things cloche malformed | The animatic uses the flat logo-lid silhouette. No Draw Things lid in any moving shot |
| art | Chrome lid | White enamelled steel, satin. It equals the profile picture's white lid |
| art | Lock the lid to the logo | The tilt is 16.01° (rim slope 0.287, measured), done by the real logo piece. Hemispherical domes are rejected |
| art | Pace for viewers up to 70 | Hook 1.5 s before the first lift. Each title on screen 2.5–4.0 s. Segui card 3.2 s. No sub-second flashes |
| art | Blur-smear "before" states | Not applicable: there are no write-on effects. If one is ever added, fill only the stroke pixels with the paper gradient |
| art | Honesty line | No documents are shown here, so the "AI can be wrong" line goes in the DM as «controlla le lettere e rigenera se serve». The caption states «Foto create con l’AI, animazione programmata da un’AI» |
| art / production | Not on the RAGIONA day | Do not post on 23/12. Suggested 26/12 at 20:00 |
| production | Follow first on the end card | Done: the bell plus «Segui» is the end card. «PROMPT» appears only in the kicker, the caption and the pinned comment |
| production | Swap only the plate's contents | A feathered swap ellipse sits on the plain porcelain band under the lid rim. Plates are aligned with an ellipse-fit similarity transform plus colour transfer. The neon has no cable, and its spill outside the ellipse is drawn in code |
| production | Resolution | Camera push capped at 1.06. More scale appears only under motion blur. Gemini 9:16 at 2K is preferred, with all edits in the same tool |
| production | One lid | The lid is cut out of the P4/P1 pair. P5 is used only if it overlaps P4's lid within 4 px. Hue is corrected toward 232° only if needed |
| production | 16° tilt held on a photo | Never: the photo lid only lifts, falls and wobbles ±1.5°. The 16° tilt is on the flat logo piece only |
| production | God rays, bloom, colour split | No god rays and no bloom. A 1 px colour split on 2 frames (f270–f271) only. Checked on a phone at half brightness |
| production | Lettering at 100% | Every plate is checked at 100%. Wrong letters are regenerated, never covered with flat type. Burnt-looking squid ink is regenerated once, then the material is switched |
| production | Draw Things only for textures and stand-ins | Yes in the main path. The Draw Things plates are an emergency path with a quality gate (§4), and never a Draw Things lid |
| production | Logistics and honesty | «Info sull'AI» on. note.md records the owner's exception (format/5-reel.md, CLAUDE.md rule 4). Notes use only the page's own numbers |
| production | Test the DM kit | §12 test plan: short, about 12-letter and apostrophe/accent names on free ChatGPT and Gemini. The video step is optional |

---

## 3. Beat sheet (frame-accurate)

Frame `fN` = N/30 s. "On twos" means the pose is sampled at ⌊t·15⌋/15. **Type never moves while it is being read.** It only squashes on impacts and swaps on impacts.

| # | Time (s) | Frames | Beat |
|---|---|---|---|
| 1 | 0.000–1.500 | f0–f44 | Hook: the lid lands, rattles, keeps the secret |
| 2 | 1.500–4.000 | f45–f119 | Reveal 1: «Giulia» |
| 3 | 4.000–4.500 | f120–f134 | Closed: swap, title B, blue tell |
| 4 | 4.500–6.500 | f135–f194 | Reveal 2: «Bar Sport» |
| 5 | 6.500–7.000 | f195–f209 | Closed: swap, title C plus comment kicker, sugar tell |
| 6 | 7.000–9.000 | f210–f269 | Reveal 3: «Nonna Rosa» |
| 7 | 9.000–9.500 | f270–f284 | The photograph prints itself |
| 8 | 9.500–9.767 | f285–f292 | Breath |
| 9 | 9.767–10.400 | f293–f311 | Under our lid: AI, then the logo |
| 10 | 10.400–11.000 | f312–f329 | The lid becomes the bell |
| 11 | 11.000–12.500 | f330–f374 | Segui: the bell rings |
| 12 | 12.500–13.000 | f375–f389 | Back into the logo |
| 13 | 13.000–14.000 | f390–f419 | It's boiling again → cut to f0 |

### 1. Hook, 0.000–1.500 (f0–f44)
- **Visual:**
  - Blue paper set: wall above the horizon line (≈ y 860), table below.
  - White plate, centre ≈ (540, 1170), ≈ 840×470 px.
  - The closed white enamel cloche (lid cut-out from P4 plus its baked shadow) over plate P1. Lid ≈ 580 px wide, rim-front line ≈ y 1250.
  - Title A top-left on the wall.
- **Motion:**
  - **f0 is an impact:** lid squash scaleY 0.97 about the rim-front line on f0–f1, micro-bounce h = 2, 1, 0 px on f2–f4.
  - Camera shake 6 px × e^(−Δt/0.06 s) on the photo layers only.
  - Puff T2 from both rim ends: screen blend 70%, scaleX 0.6 → 1.4, gone by f12.
  - Title A springs back from wdth 92, +8 px (spring 8 frames).
  - Hops, on twos: f15 right end +4 px; f22 left end +6 px; f30 right end +9 px.
  - Chatter f32–f39: alternating ends, +2 to +4 px, seeded.
  - Steam-tell wisps (T1, 40%) escape from the lifted side, f15–f44.
  - Anticipation dip f40–f44: lid +3 px down, scaleY 0.98.
  - Camera push 1.000 → 1.010.
- **Text:** «Il tuo [nome], / servito dall’AI.» Present from f0, no fade-in.
- **Sound:** sample 0 = enamel clack + 55 Hz thump + air puff. Tinks at f15, f22, f30. Chatter clicks. Soft steam hiss. Eighth-note glass ticks at −30 dB start here.

### 2. Reveal 1 «Giulia», 1.500–4.000 (f45–f119)
- **Motion:**
  - f45–f53 lift: h 0 → 1150 px, easeOutCubic. The lid leaves through the top edge, passing behind the title, with motion blur.
  - Under-lid darkness fades over the first 80 px of h. The baked shadow fades by h = 180.
  - Ding: exposure +0.25 EV decaying over 8 frames; camera punch +3%, τ 0.15 s.
  - Push 1.010 → 1.030.
  - Two T1 steam ribbons rise from the pasta: screen 55%, 40 px/s, curl-noise warp, fade near the top. Parallax: wall 0.92, steam 1.12.
  - f113–f119 fall: h 1150 → 0, gravity t²; the shadow fades in under h 180.
- **Text:** title A holds.
- **Sound:** f45 rising whoosh + **DING D6** (service bell). Steam hiss swells. f113 falling whoosh.

### 3. Closed 1, 4.000–4.500 (f120–f134)
- **Motion:**
  - f120 impact as at f0, puff at 50%. **Swap P1 → P2** under the closed lid on f120.
  - Type swap: title A words go wdth 100 → 25 and fade (f120–f124); title B words go 25 → 106 → 100 (f121–f130, 2-frame stagger per word).
  - The keyword box springs from «nome» to «locale» (critically damped, ω = 2π·5 Hz).
  - Tell: an additive line under the front rim, 6 px, #8595FF→white, f124–f134, with dips at f127 and f131.
- **Text:** «Anche il tuo / [locale].»
- **Sound:** clack + thump. A 100 Hz neon hum fades in at −34 dB, with two crackles at the dips.

### 4. Reveal 2 «Bar Sport», 4.500–6.500 (f135–f194)
- **Motion:**
  - f135–f143 lift as before, with ding flash and punch.
  - Neon flickers: f140–f141 to 40%, f168–f169 to 55%. Each multiplies the brightness of the neon mask, and the code glow follows: blur 18 px of the mask, additive 35%, extending outside the swap ellipse onto the plate rim and the paper.
  - Push 1.030 → 1.045.
  - f188–f194 fall.
- **Text:** title B holds.
- **Sound:** **DING F#6**. Neon hum (100 Hz + 200/300 Hz harmonics) with crackles on the flickers. f188 falling whoosh.

### 5. Closed 2, 6.500–7.000 (f195–f209)
- **Motion:**
  - f195 impact, puff 60%. **Swap P2 → P3.**
  - Type swap as at f120; the box springs from «locale» to «ami».
  - Kicker expands wdth 25 → 100 (f196–f204).
  - Sugar tell: hop f202 (+4 px) with a small T2 puff (30%, scale 0.6).
- **Text:** kicker «Lo vuoi? Commenta «PROMPT».» above «E il nome di / chi [ami].»
- **Sound:** clack + thump. The neon hum stops at f195. Tink at f202. A soft sugar sift begins.

### 6. Reveal 3 «Nonna Rosa», 7.000–9.000 (f210–f269)
- **Motion:**
  - f210–f218 lift, with ding flash and punch.
  - Push 1.045 → **1.060** (the cap).
  - Sugar haze: T2 at 15%, drifting 10 px/s.
  - f264–f269 fall, faster (6 frames).
- **Text:** kicker + title C hold.
- **Sound:** **DING A6**. Sugar sift. Riser f233–f269: pink-noise band 300 → 2500 Hz + sine 220 → 880 Hz, −24 → −14 dB.

### 7. The photograph prints itself, 9.000–9.500 (f270–f284)
- **Motion:**
  - f270 heavy impact: 8 px shake, RGB split 1 px on f270–f271, full T2 puff (100%, 18 frames).
  - All type collapses: wdth → 25 + fade, f270–f274; the keyword box shrinks to 0.
  - **Screen-print shader** on the whole photo frame: bands N = 8, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 2 on f270–f281.
  - **Flatten**, f279–f284:
    - the plate region squashes vertically into a 10 px white capsule (the **plate line**) on the lid's rim-front line, 1.15 × the lid width;
    - the lid's two-tone silhouette squashes ×0.85 toward its rim;
    - f283–f285: 2-frame dissolve into the **leveled logo lid**, aligned within 4 px.
  - The field cross-fades to the foto-profilo gradient (f281–f285). Grain drops from 3% to 1.5%.
- **Sound:** heavy clack + 42 Hz sub boom (0.6 s). A "squeegee" pull f270–f282 (rubbery band-passed noise sweeping 800 → 1600 Hz with a 30 Hz flutter). Ticks stop at f270.

### 8. Breath, 9.500–9.767 (f285–f292)
- **Visual:** the flat profile-picture world, still: gradient field, white plate line, white flat lid level on it. Only the grain moves.
- **Sound:** near-silence, room tone at −46 dB.

### 9. Under our lid: AI, 9.767–10.400 (f293–f311)
- **Motion:**
  - f293–f302: the flat lid goes from "rest" (leveled, translated +305 logo px) to the logo pose. It rotates −16° → 0° relative to the logo pose (rest is the pose rotated −16°) about the right rim end-cap (1510.3, 198.7), easeOutBack with 8% overshoot. On screen: it lifts and tilts, left side up, to 16°.
  - f295–f305: the «AI» piece rises from +300 logo px to 0 (easeOutCubic), clipped to above the plate line.
  - f300–f308: the plate line retracts from both ends to 0.
  - f300–f312: group pull-back G0 → G1 (easeInOutCubic, motion blur). «Scopri» slides in from −600 logo px.
  - f312: lock, with a 6 px settle on f312–f315.
- **Text:** none. The real logo is the text.
- **Sound:** f293 bell **chord D6+F#6+A6** + 48 Hz sub (0.8 s) + soft air. A pad (D add9, −28 dB) fades in at f300. Metallic lock click at f312.

### 10. The lid becomes the bell, 10.400–11.000 (f312–f329)
- **Motion:**
  - f312–f319: the full logo holds.
  - f320–f330: the lid piece leaves the logo. Its centroid follows a quadratic Bezier (817, 842) → (800, 470) → (540, 470). Rotation 16° → 0°, scale 0.47 → 0.77 screen px per logo px. Its pivot moves from the right cap to the knob.
  - f323–f331: the «i» dot leaps on a parabola from (666, 909) to (540, 562), apex at y 502. Squash/stretch: 0.8×/1.25× in flight, 1.2×/0.8× on landing for 2 frames. Scale 0.47 → 0.77. It hangs under the rim as the clapper.
  - f324–f331: the «Segui» box lands like a lid. It starts rotated 16° about its right end and 36 px higher, and settles to 0° with a 2° overshoot.
- **Text:** «Segui»
- **Sound:** f320 upward whoosh, f326 soft thock (box), f331 high pip (clapper lands).

### 11. Segui: the bell rings, 11.000–12.500 (f330–f374)
- **Motion:**
  - Bell = damped pendulum about the knob centre: θ = Σ A_k·e^(−Δt/0.6)·sin(2π·2.4·Δt). A = 12° at f330, 8° at f345, 5° at f360.
  - Clapper = second pendulum, 2 frames behind, 1.3× amplitude.
  - f333–f342: the subline expands (wdth 25 → 100, 2-frame stagger per word).
  - The field's top-left glow breathes ±1% at 0.2 Hz.
- **Text:** «Segui» plus subline A «Prompt pronti e AI / spiegata semplice». Version B: «Ogni giorno l’AI / che funziona davvero».
- **Sound:** f330 **DING**: handbell D6, 1.8 s, with clapper tiks 60 ms later. f345 ring at −4 dB, f360 ring at −8 dB. The pad sustains. Ticks return at −32 dB.

### 12. Back into the logo, 12.500–13.000 (f375–f389)
- **Motion:** reverse Bezier back to the logo pose: rotation 0 → 16°, scale 0.77 → 0.47, pivot back to the right cap. The dot hops home f381–f389.
- **Sound:** soft whoosh. E7 tink at f389.

### 13. It's boiling again, 13.000–14.000 (f390–f419)
- **Motion:**
  - f390: the lid lands on «AI» (2-frame squash).
  - Hops on twos: f397–f404 and f412–f419. Each lifts 22 px and rotates −4° (right side up) about the left cap (1178.3, 103.4).
  - The first hop lands at f405. The second falls into the cut: **f420 ≡ f0**, the real lid landing on the real plate.
  - The pad is gone by 13.4 s.
- **Text:** «Segui» and the subline hold until the cut. At f0, title A.
- **Sound:** enamel clacks at f390 and f405 (−6 dB). The f420 clack is sample 0 of the loop.

---

## 4. Assets

**Owner workflow.** Use one chat in Gemini (preferred: 9:16 at 2K, edits stay pixel-faithful) or ChatGPT. Make P1 first, then P2, P3 and P4 as **edits of P1**, re-attaching P1 before each edit. Send the files in chat. The prompts are saved in `prompt-immagini/*-owner.txt`. The Draw Things versions are in `*-dt.txt` and all pass `strumenti/immagine.py controlla`. Copy everything into the post folder.

**Quality gate (immagini-mac.md rubric, every image, at 100% zoom):**
- lettering spelled and shaped right;
- everything inside the inner well;
- the plate whole and in the same place;
- the set blue, not violet;
- whites neutral, no yellow;
- nothing that looks plastic or rendered;
- the lid a single low dome (no double domes) with logo proportions.

Any score below 4 means one fix round, then a new prompt.

### P1-giulia (owner) — master plate, reveal 1
- **Format:** 9:16 at the largest size (Gemini 2K), or 2:3 1024×1536 (ChatGPT). Prep extends 150 px at top and bottom.
- **Owner prompt (English):**

> Editorial still-life photograph for a design magazine. Vertical 9:16 portrait at the largest size you can make (if 9:16 is not offered, use 2:3 portrait, 1024×1536). Shot on a medium-format camera with a 50mm lens from about 35 degrees above the table, everything in sharp focus. The whole set is matte seamless paper in electric ultramarine blue, close to #2340FF: a tabletop that fills the lower part of the frame and, behind it, a wall of the same blue in a slightly deeper shade, meeting the table in a straight, soft horizontal line about 45% of the way down the frame. A round white porcelain dinner plate with a wide flat rim sits centred left to right, its centre about 61% of the way down, the plate filling about 78% of the frame width. In the shallow inner well of the plate lies the name “Giulia” (capital G, then lowercase), cut from freshly cooked black squid-ink pasta about half a centimetre thick, glossy with a thread of olive oil, in clean, bold, rounded letters that read left to right toward the camera and fill about 80% of the inner well. The wide rim of the plate stays clean and white, and everything on the plate stays inside the inner well. A large softbox from the upper left and a small hard spotlight from the same side cast crisp, short shadows toward the lower right, deep navy on the blue paper. A few grains of semolina lie on the paper beside the plate and one drop of oil shines on the rim. The upper 40% of the frame is the smooth, empty blue wall. Palette: ultramarine blue, white and black, with cool neutral whites. It must look like a real photograph of real objects.

- **Draw Things fallback** (new image, `--formato storia --varianti 2`, 235 words):

> Editorial still-life photograph in a clean studio style, shot on a 50mm lens from about 35 degrees above the table, vertical composition. A round white porcelain dinner plate with a wide flat rim sits centered left to right in the lower half of the frame, its center about sixty percent of the way down, filling about three quarters of the frame width. In the shallow inner well of the plate lies the name “Giulia”, with a capital G, cut from glossy black squid-ink pasta about half a centimeter thick, in bold rounded letters that read left to right toward the camera and fill most of the well, while the wide rim of the plate stays clean and white. A large soft white light from the upper left and a small hard spotlight from the same side cast crisp short shadows of the plate and the letters toward the lower right. The tabletop is matte seamless paper in electric ultramarine blue (#2340FF), and the shadows on it are deep navy blue. A few grains of semolina lie on the blue paper beside the plate, and a single drop of olive oil shines on the rim. Behind the table, a wall of the same blue in a slightly deeper shade meets the tabletop in a straight horizontal line just above the middle of the frame, and the upper part of the frame is this smooth empty blue wall.

### P2-bar-sport (owner, edit of P1) — reveal 2
> Edit image 1 (attach it again first). Replace only the pasta letters with the words “Bar Sport” made of glowing neon glass tubing in electric cobalt blue (#2340FF) with a bright white core, bent into a rounded script with a capital B and a capital S, lying flat in the inner well of the plate and facing the camera, filling about 80% of the well. The tubing ends in two small black electrode caps that rest inside the well. The neon casts a soft blue glow on the white porcelain around the letters. Keep everything else exactly as in image 1: the plate and its position, the clean wide rim, the blue paper table and wall, the horizon line, the light from the upper left, the shadows, the framing and the image size.

- **Draw Things fallback** (`--base` the chosen P1, no `--formato`, 107 words):

> Replace the black pasta letters in the inner well of the plate with the words “Bar Sport” made of glowing electric cobalt blue neon glass tubing with a bright white core, bent into a rounded script with a capital B and a capital S, lying flat and facing the camera, the tubing ending in two small black electrode caps inside the well. The neon throws a soft blue glow on the white porcelain around the letters. Keep the plate, its wide clean rim, the blue paper table and wall, the horizon line, the light from the upper left, the shadow direction and the framing exactly the same.

### P3-nonna-rosa (owner, edit of P1) — reveal 3
> Edit image 1 again (attach it again first). Replace only the pasta letters with a low, round dark chocolate cake, about half as wide as the plate and about 4 cm tall, standing in the centre of the inner well, with a smooth matte cocoa top. On the top, the words “Nonna” and “Rosa” are stencilled in fine white powdered sugar on two lines, “Nonna” above “Rosa”, in clean rounded letters facing the camera, sharp and readable, with a light dusting of sugar on the plate around the base of the cake, inside the well. The cake casts a short, crisp shadow toward the lower right. Keep everything else exactly as in image 1: the plate, the rim, the blue set, the horizon line, the light, the shadows, the framing and the image size.

- **Draw Things fallback** (`--base` P1, 122 words):

> Replace the black pasta letters in the inner well of the plate with a low round dark chocolate cake about half as wide as the plate, standing in the center of the well, with a smooth matte cocoa top. On the top of the cake the words “Nonna” and “Rosa” are stenciled in fine white powdered sugar on two lines, in clean rounded letters facing the camera, and a light dusting of sugar lies on the plate around the base of the cake. The cake casts a short crisp shadow toward the lower right. Keep the plate, its wide clean rim, the blue paper table and wall, the horizon line, the light from the upper left and the framing exactly the same.

### P4-coperchio-chiuso (owner, edit of P1) — the lid, frame 0, cover, loop
The lid's proportions come from the measured logo-bianco.png:
- leveled lid 390×172 px;
- dome ≈ 3:1;
- rim sticks out 16% of the dome width on each side, rim thickness 11% of the total width;
- knob pill ≈ 21% of the dome width, aspect 2.5:1.

> Edit image 1 again (attach it again first). Cover the inner well of the plate with a closed serving cloche resting level on the plate and hiding the letters completely. The cloche is white enamelled steel with a satin glaze: a low, wide dome about three times as wide as it is tall, on a thick rounded rim that sticks out beyond the dome on both sides by about one sixth of the dome's width, with a thin cobalt-blue enamel edge along the bottom of the rim, and a small horizontal pill-shaped knob sitting directly on top of the dome, about one fifth of the dome's width. The rim rests on the inner part of the plate's flat rim, so a band of white plate stays visible all around it. The softbox draws one broad, soft highlight across the upper left of the dome, the right side of the dome picks up a faint blue from the room, and the lower band of the dome softly reflects the white plate. A tiny chip in the enamel near the right end of the rim shows a speck of dark steel. The cloche casts a crisp, short shadow toward the lower right. Keep everything else exactly as in image 1: the plate, the blue paper set, the horizon line, the light, the framing and the image size. It must look like a real photographed object: satin enamel on steel, not glossy plastic.

- **Draw Things fallback** (`--base` P1, 143 words). Emergency use only, and only if it passes the gate (a single dome):

> Place a closed serving cloche of white enamelled steel with a satin glaze over the inner well of the plate, resting level on it and hiding the letters: a low wide dome about three times as wide as it is tall, on a thick rounded rim that sticks out past the dome on both sides, with a thin cobalt blue enamel edge along the bottom of the rim and a small horizontal pill-shaped knob on top of the dome. The soft light from the upper left draws a broad highlight on the upper left of the dome, the lower band of the dome reflects the white plate, and the cloche casts a crisp short shadow toward the lower right. Keep the outer rim of the plate, the blue paper table and wall, the horizon line, the light and the framing exactly the same.

### P5-coperchio-png (owner, OPTIONAL) — ask only if the P4 − P1 cut-out fails the edge check
> From the image with the closed cloche, show only the cloche: the same white enamel cloche with its cobalt-blue rim edge and pill-shaped knob, at exactly the same size, angle, position and lighting, alone on a fully transparent background. Output a PNG with an alpha channel, on the same canvas size as image 1, with the rest of the canvas empty and transparent.

- Use it only if it overlaps P4's lid within 4 px.
- **Draw Things fallback** (new image, `--formato storia`, 180 words, cut out by luminance key):

> Product photograph in a clean studio style, shot on a 50mm lens from about 35 degrees above, vertical composition. In the center of the frame rests a single closed serving cloche of white enamelled steel with a satin glaze, filling about three quarters of the frame width: a low wide dome about three times as wide as it is tall, on a thick rounded rim that sticks out past the dome on both sides, with a thin cobalt blue enamel edge along the bottom of the rim and a small horizontal pill-shaped knob sitting directly on top of the dome. A large soft white light from the upper left draws one broad highlight across the upper left of the dome, while the right side of the dome rolls off into a soft blue-grey. A tiny chip in the enamel near the right end of the rim shows a speck of dark steel. The cloche stands on a flat matte black surface that merges into a smooth, even matte black background, so its white silhouette stands out cleanly from edge to edge.

### T1-vapore (Draw Things primary) — steam ribbons and tells
- **Format:** `--formato storia --varianti 2`, 148 words. Screen blend.

> Studio photograph of rising steam, shot on a 50mm lens at eye level, vertical composition. Three slender ribbons of soft white steam rise from a small area just above the bottom edge in the center of the frame, twisting gently around each other in the lower half and opening into separate thin curls in the upper third, where they fade into faint threads before reaching the top edge. The steam is translucent, with fine swirling filaments along its edges and a denser milky core near the bottom where it begins. A narrow cool white light from the upper left makes the left edges of the plumes glow, while their right sides fade softly into the dark. A few tiny droplets of condensation catch the light near the base of the plumes as small bright points. The background is a smooth, even, pure matte black from edge to edge.

- **Owner version** (optional): «Studio photograph of three slender ribbons of soft white steam … Vertical 9:16. Output a PNG with a fully transparent background (soft alpha around the steam); if transparency isn't available, a flat pure black background.» The full text is in `t1-vapore-owner.txt`.

### T2-sbuffo (Draw Things primary) — impact puffs, sugar tell, sugar haze
- **Format:** `--formato orizzontale`, 154 words. Screen blend.

> Studio photograph of a burst of white vapour and fine powder escaping sideways, shot on a 50mm lens at eye level, horizontal composition. Along a thin horizontal line across the lower third of the frame, a dense low band of white mist and fine white powder bursts outward to the left and to the right, as if pushed out from under a lid that has just landed, rolling into small round billows that grow larger, softer and more transparent toward both side edges and rise a little into the middle of the frame. The center of the band is thick and bright, and the outer billows break into fine specks of powder that catch the light as tiny points. A hard cool white light from the upper left lights the tops of the billows, while their undersides fall into soft grey. The background is a flat, even, pure matte black from edge to edge.

- **Owner version** (optional): in `t2-sbuffo-owner.txt` (landscape 4:3, transparent PNG, or flat black).

### L1-logo-bianco-pezzi (official file, no generation)
Split `brand/logo/ufficiale/logo-bianco.png` (1538×600) by alpha into 4 pieces on the same canvas:

| Piece | Region | Notes |
|---|---|---|
| lid | alpha in x ≥ 1100, y ≤ 232 | bbox 1157–1532 × 4–220 |
| dot | x 995–1080, y 215–291 | bbox 1004–1066 × 226–283, centre (1035.1, 254.3) |
| AI | x ≥ 1140, y ≥ 235 | bbox 1169–1524 × 241–519 |
| Scopri | the rest | «Scopri» without the dot |

Measured anchors (logo px):
- rim slope 0.2869, i.e. **16.01°**;
- right rim end-cap centre **(1510.3, 198.7)**, the tilt pivot;
- left cap centre (1178.3, 103.4);
- knob centre (1381.6, 20.3);
- lid centroid (1355.9, 110.7).

The **leveled lid** is the lid piece rotated +16.01° (PIL `rotate`, counter-clockwise) about the right cap: bbox 1143–1532 × 50–220, centre x 1337.5, knob centre ≈ (1337.5, 62).

Each piece is pre-rendered at 2×: Lanczos ×2, then α' = smoothstep(0.42, 0.58, α), so it stays crisp when magnified up to 1.5×. Reassembled, the pieces must equal the PNG (≤ 1 px error).

### L2-foto-profilo (reference only)
The field gradient to match:
- top-left #5D74FE;
- centre #2E4AFF / #2340FF;
- bottom-right #1C34D4;
- hue 232°.

White shapes: lid x 364–716, AI x 375–708 × 511–771.

### Code assets
C1 prep · C2 photo compositor · C3 screen-print morph · C4 flat world · C5 type · C6 cover. See §5, §6 and §10.

**Emergency path.** If the owner can't send images:
- Draw Things P1–P3 are used only if they pass the gate.
- The lid must come from a P4 or P5 that passes the gate. If neither passes after 2 rounds, we ask the owner for **P4 only** (the minimum). We never fake a photo lid with a flat shape.
- Wrong Draw Things lettering after 2 rounds: that plate becomes openly graphic (kinetic type on the empty plate in perspective), never passed off as a photo.

---

## 5. Motion system

**Principle.** The images are generated stills, the real logo pieces and 2D type. The code only moves, relights, masks and transitions them. There is no 3D rendering and no glass or chrome.

### 5.1 Files
```
carousels/2026-12-23-reel-motion-scopri/
  prompt-immagini/   p1…p5 (-owner/-dt), t1, t2
  media/             owner originals + Draw Things outputs (JPG + JSON with seed)
  scene/index.html, scene.js, shaders/*.glsl, timeline.json, prep.json
  scene/assets/      plates 1080×1920, lid.png, lid-shadow.png, masks, logo pieces @2x, T1/T2, fonts/*.woff2
  tools/             prep.py, audio.py, qa.py + render-frames.cjs, render-parallel.sh, encode.sh, contact.py
  animatic.mp4, reel.mp4, reel-b.mp4, reel-foley.mp4, reel-muto.mp4, reel-copertina.jpg, contact-sheet.jpg
  caption-reel.txt, commento-fissato.txt, prompt-dm.txt, note.md, fonti.md
```
The render tools are copied from `/tmp/claude-0/s/338458521755/scratchpad/motion/tools/`. **timeline.json** is the single source of truth. It holds every event in frames (impacts, hops, lifts, falls, swaps, type in/out, morph, chord, bell, rings, hops), and both scene.js and audio.py read it, so picture and sound can't drift. Every sound is placed at its event's frame time.

### 5.2 Prep (`prep.py`, numpy + PIL only, no scipy)
1. **Size.** 9:16 → Lanczos to 1080×1920. 2:3 → 1080×1620, then extend 150 px top (wall) and 150 px bottom (table): per-column linear extrapolation of the 40 edge rows plus grain matched to a flat patch's standard deviation. A corner watermark, if present, is patched with the paper colour.
2. **Plate fit.**
   - White mask: S < 0.18 and V > 0.80, in the lower 65%; keep the largest component.
   - Algebraic least-squares ellipse fit on its boundary → (cx, cy, a, b).
   - Horizon = the row of maximum |d(mean luma)/dy| between 30% and 60% of the height.
3. **Register** P2, P3 and P4 to P1: a similarity transform that maps their plate ellipses onto P1's. Refine ±3 px by minimising the difference in the plate-rim ring (0.80–0.95 of the ellipse).
4. **Colour transfer.** Per channel, match mean and standard deviation to P1 on the rim ring and the table ring (1.05–1.25).
5. **Grade LUT** (all plates):
   - **hue lock:** S > 0.30 and hue 205–255° → hue 232°;
   - whites neutral: brightest plate area → #F5F5F7, |a*|, |b*| ≤ 2;
   - paper shadows no darker than #0F26BD;
   - hues 35–75° clamped to S ≤ 0.15 (no yellow), except inside the cake mask.
6. **Lid cut-out** (P4 vs P1):
   - D = max|P4 − P1|; M = blur1.5(D) > 0.08.
   - Shadow S = (luma P4 < luma P1 − 0.03) ∧ (hue difference < 15°).
   - Lid = M ∧ ¬S: largest component, closed with PIL MaxFilter/MinFilter.
   - Fit the parametric silhouette (rim capsule, low dome, pill knob, logo proportions, perspective squash) by least squares on boundary points.
   - α = silhouette ∩ dilate(lid, 2), feather 1.2 px. Decontaminate RGB within 2 px of the edge.
   - Output `lid.png` plus meta: bbox, **rim-front line**, left and right rim ends, footprint ellipse, knob.
   - Gate: the edge must hug the cobalt rim line; no blue halo over 1 px.
7. **Baked shadow:** R = clamp(P4/P1, 0, 1) inside S plus a 40 px ring around the footprint; 1 elsewhere; blur 1.5 → `lid-shadow.png` (multiply).
8. **Swap ellipse** = footprint × 0.95, feather 16 px inward. Check that its band is plain porcelain in P1–P3 (ring difference < 4/255).
9. **Masks:**
   - neon: P2, luma > 0.82 inside the swap ellipse;
   - cake: P3;
   - pasta: P1;
   - plate: P1 white region, used for the flatten.
10. **Logo pieces** (L1) and `prep.json`.

### 5.3 Scene page
- 1080×1920 CSS px. One **WebGL2** canvas (SwiftShader, launch flags as in render-frames.cjs) draws all image layers through FBOs. A **DOM** layer on top holds the type.
- `window.__ready` is set after textures, fonts and font checks are done.
- `window.renderFrame(t)` sets the whole state as a pure function of t, then `gl.finish()`. No CSS animations or transitions, no clocks, no unseeded random.
- Output frame n = ⌊t·30 + 1e-6⌋. PRNG = mulberry32(hash(eventId, n)).
- Grain and noise are seeded by n, so the sub-frames of one frame share grain.
- Query flags:
  - `?animatic=1` (Draw Things plates plus the flat logo-lid stand-in);
  - `?sub=B` (subline B);
  - `?cover=1`;
  - `?debug=safe|noshake`.

### 5.4 Photo world (f0–f284), back to front, rendered into FBO A
1. **Plate composite** C = mix(P1, Pk, swapEllipse): k = 1 for f0–f119, 2 for f120–f194, 3 from f195. Split at the horizon (40 px feather): wall layer at parallax 0.92.
2. **Neon wash** (f135–f194): additive blur18(neon mask) × flicker × 0.35, allowed outside the ellipse.
3. **Under-lid darkness:** multiply ellipse (the footprint, 30 px feather) at 0.85·(1 − smoothstep(0, 80, h)). During hops it follows the lifted side as a dark wedge.
4. **Baked shadow:** multiply lid-shadow.png, offset (+0.35h, +0.25h), blur 2 + 0.06h, opacity 1 − smoothstep(0, 180, h).
5. **Lid:** lid.png, translate (0, −h), rotate θ about the active rim end (|θ| ≤ 1.5°), squash scaleY 0.97 on impact frames.
6. **Steam:** T1 sprites, screen blend, scroll 40 px/s, curl-noise displacement (amplitude 12 px, scale 180 px). Tell wisps come from the gap.
7. **Puffs:** T2 anchored at both rim ends; impacts I0–I2 at 50–70% for 12 frames, I3 at 100% for 18 frames.
8. **Tells:** the neon line (f124–f134); the sugar puff (f202).
9. **Camera:** scale = push(t) × punch(t) about the plate centre.
   - push: piecewise linear through (f0, 1.000), (f45, 1.010), (f120, 1.030), (f195, 1.045), (f269, 1.060), never above 1.060;
   - punch: +3% at dings, τ 0.15 s;
   - shake: 6 px (8 px at I3) × e^(−Δt/0.06) × seeded noise;
   - parallax: wall 0.92, plate and lid 1.0, steam 1.12;
   - the type layer is **not** in the camera.
10. **Finish:** vignette 5%, grain 3% luma, ding exposure +0.25 EV over 8 frames, RGB split 1 px on f270–f271 only.

**Lid kinematics** come from timeline events:
- lift: 8 frames, easeOutCubic, to h = 1150;
- fall: 7 frames (6 at I3), h ∝ (1 − τ)², from 1150 down to 0;
- hops: on twos, as in §3;
- dip: −3 px;
- impact: squash, then micro-bounce 2–1–0 px.

### 5.5 Screen-print morph (C3), f270–f285
A shader on FBO A:
- L = luma; N(f) = [8, 8, 7, 6, 5, 4, 4, 3, 3, 2, 2, 2] for f270–f281, then 2.
- Lq = floor(L·N)/(N − 1), mapped on the ramp #1C34D4 → #2340FF → #5D74FE → #FFFFFF.
- White bands get a 3×3 max ("ink spread").

**Flatten, f279–f284:**
- the plate-mask region is remapped vertically about the rim-front line to a 10 px capsule, width 1.15 × lid width;
- the lid region squashes ×0.85 toward its rim;
- f281–f285: the field cross-fades to the clean gradient;
- f283–f285: the lid cross-dissolves into the leveled logo lid at group scale **s0 = W_lid/390** (default 580/390 = 1.487), aligned on the rim-front line and centre x (≤ 4 px).

### 5.6 Flat world (C4), f285–f419
- **Field:** `radial-gradient(70% 50% at 10% 0%, rgba(255,255,255,.14), transparent 70%)` over `linear-gradient(150deg, #5D74FE 0%, #2E4AFF 40%, #2340FF 60%, #1C34D4 100%)`. Match foto-profilo.png within ΔE 3. Grain 1.5%.
- **Group transform** screen = T + s·p (p in logo px):
  - G0: s0, T0 = (540 − 1337.5·s0, y_rimfront − 525·s0), i.e. (−1449, 469) by default;
  - G1: s = 0.47, T = (180, 790);
  - G0 → G1 over f300–f312, easeInOutCubic.
- **Rotation convention:** screen/CSS, y down, positive angles clockwise. The PNG's lid is the level lid turned +16.01° clockwise.
- **Lid "rest" pose** = `rotate(−16.01°)` about the right cap centre (1510.3, 198.7), then `translate(0, +305)` logo px. The lid is then level, with its rim on the plate line at logo y 525. **Logo pose** = identity.
- f293–f302: rest → logo pose, with e = easeOutBack(8%) and transform = translate(0, 305·(1−e)) · rotate(−16.01°·(1−e)) about the right cap. **Bell pose** = rotate(−16.01°), positioned by its leveled bbox centre. **Hops** use a negative rotation about the left cap, which lifts the right side.
- **AI:** (0, +300) → 0 on f295–f305, clipped to logo y < 525 until f308.
- **Plate line:** white capsule at logo y 525, width 1.15 × lid; retracts to 0 on f300–f308.
- **Scopri:** extra x −600 → 0 on f300–f312.
- **Lockup at G1:**
  - lid x 724–900, y 792–893;
  - AI x 729–896, y 903–1034;
  - Scopri x 180–681, y 896–1071;
  - dot centre (666.5, 909.5);
  - lid centroid (817.3, 842.0).
- **Bell** (screen px, scale 0.77): leveled bbox 390–690 × 405–535, pivot = knob (540, 414). Clapper centre (540, 562), 48 px.
- Bell motion, swing, return and hops are as in §3.

### 5.7 Type layer (C5)
DOM spans, Google Sans Flex served locally (§6). Styles are set inline per frame. One shared keyword-box element moves between word rectangles on a critically damped spring.

### 5.8 Render and encode
- Add `--shutter 0.5` to render-frames.cjs: t = (⌊i/sub⌋ + 0.5·(i mod sub)/sub)/fps, for a 180° shutter.
- Animatic:

```
node tools/render-frames.cjs scene/index.html out/anim --fps 30 --dur 14 --query animatic=1     # ≈2 min
bash tools/render-parallel.sh scene/index.html out/final 3 --fps 30 --dur 14 --sub 4 --shutter 0.5
python3 tools/audio.py scene/timeline.json out/reel.wav out/reel-foley.wav                    # circular 14 s buffers
bash tools/encode.sh out/final reel.mp4 --fps 30 --sub 4 --crf 14 --audio out/reel.wav
bash tools/encode.sh out/final reel-foley.mp4 --fps 30 --sub 4 --crf 14 --audio out/reel-foley.wav
bash tools/encode.sh out/final reel-muto.mp4 --fps 30 --sub 4 --crf 14
# B: re-render only f333–f419 with --query sub=B into a copy of out/final, then encode reel-b.mp4
python3 -I tools/contact.py out/final contact-sheet.jpg --every 15 --fps 30 --sub 4
```

Estimated cost: 1680 sub-frames at ≈ 0.3–0.4 s each, about 4 min with 3 workers (the pipeline test measured 0.23 s per frame).

---

## 6. Typography
Google Sans Flex only (wght 100–1000, wdth 25–151, opsz 6–144), sentence case, typographic apostrophes (dall’AI, l’AI), guillemets «PROMPT». «AI» is always uppercase. No emoji, outlines, glow, italics or typewriter effect.

**Fonts.**
- Download the variable woff2 files (latin + latin-ext) from the Google Fonts CSS2 API into `scene/assets/fonts/`.
- `@font-face { font-weight: 100 1000; font-stretch: 25% 151%; }`
- Before `__ready`:
  - `document.fonts.load()` for every weight and size used;
  - `document.fonts.ready`;
  - assert `document.fonts.check("720 120px 'Google Sans Flex'", 'Aàè€«»')`;
  - width test: «Commenta» at wdth 25 / wdth 100 must be < 0.70 (measured 320/524 = 0.61). Arial would give 1.0.
- Abort the render on any failure.

| Element | Size | Axes | Colour | Position |
|---|---|---|---|---|
| Titles A/B/C (2 lines) | 120 px, line height 125 | wght 720, wdth 100, opsz 120, tracking −0.02em | #F5F5F7 | x 72, line tops 318 / 443 (measured widths ≤ 742 px) |
| Keyword box | — | — | white #FFFFFF box, #0F26BD text | padding 0 .1em, radius .08em, one per title |
| Kicker | 46 px | wght 560 («PROMPT» 800) | #F5F5F7 at 90% | x 72, top 240 (682 px wide) |
| «Segui» | 120 px | wght 800 | #0F26BD in a white box 338×130, radius 10 | x 371–709, y 610–740 |
| Subline A/B (2 lines) | 46 px, line height 56 | wght 520, opsz 46 | #F5F5F7 at 88% | centred, top 1110, ≤ 450 px wide (measured A 384/383, B 322/450) |
| Logo | — | — | real PNG pieces only, never retyped | §5.6 |

**Motion rules:**
- **impacts:** wdth 100 → 92 → 100 plus 8 px drop, spring over 8 frames;
- **line swaps:** the old line goes wdth 100 → 25 and fades (5 frames); the new line goes 25 → 106 → 100 (8 frames, 2-frame word stagger);
- the keyword box springs from word to word;
- the box weight pulses 720 → 800 → 720 on dings;
- «Segui» weight breathes ±40 with the bell's ring.

## 7. Colour
- **Photo world:**
  - set hue locked at 232° (#2340FF);
  - lit paper #3550FF–#4760FF, shadows #1A32D1–#0F26BD;
  - porcelain and enamel neutral #F5F5F7 with blue bounce on shaded sides;
  - pasta #0A0A0D–#1A1A22; chocolate brown allowed only inside the cake mask.
  - **No yellow, gold, purple or violet:** saturated pixels stay within hue 226–238°.
- **Flat world:** the foto-profilo gradient above, logo pieces and plate line #FFFFFF.
- **Type:** #F5F5F7. Boxes white with #0F26BD text (the brand rule for blue backgrounds).
- **Contrast:** white on #2340FF 6.5:1; #0F26BD on white 10.3:1.
- **Accent palette only:** #2340FF, #8595FF (neon tell), #0F26BD, #F5F5F7, #0A0A0D. Grain 3% on photos, 1.5% on flat.

## 8. Sound
Original audio, synthesised in numpy at 48 kHz stereo from timeline.json, with no stock samples. It is mixed as a **circular 14.000 s buffer**: anything past 14 s is added back at t − 14, so the loop can't click.

**The motif.** The service-bell dings rise D6 → F#6 → A6 (one per reveal). They resolve into the D-major bell chord at the AI reveal. The follow bell is a D6 handbell. This becomes the page's sonic logo.

- **Enamel clack** (impacts f0, f120, f195, f270, f390, f405, and f420 = f0):
  - modal partials 1180/2730/4410/6650 Hz, amplitudes 1/0.6/0.35/0.2, τ 0.18/0.11/0.07/0.04 s;
  - 3 ms noise transient + 150 Hz body (40 ms) + 55 Hz sub falling 70 → 50 Hz (120 ms);
  - a faint 1.1 kHz enamel ring (0.4 s);
  - ±3% seeded detune;
  - I3 is +3 dB with a 42 Hz boom (0.6 s).
- **Hops, chatter:** the same model at −18 dB.
- **Whooshes:** pink noise band-pass sweeping up (500 → 3500 Hz, 0.22 s) on lifts and down (3000 → 600 Hz, 0.25 s) on falls.
- **Reveal dings:** partials ×1, 2.0, 2.76, 5.4, 8.9 with τ 1.4/0.9/0.6/0.3/0.15 s, 3 ms strike, 0.3% detune for beating, a 0.6 s room reverb (FFT convolution with an exponential noise impulse response).
- **Textures:**
  - steam hiss: pink noise high-passed at 2.5 kHz, −32 dB;
  - neon hum: 100 Hz + harmonics at −34 dB, crackles on the flickers;
  - sugar sift: granular noise at −36 dB;
  - riser: f233–f269;
  - squeegee: f270–f282.
- **Pulse:** "fork on glass" ticks on every eighth note, ±2 dB seeded velocity: −30 dB on f0–f269, silent on f270–f329, −32 dB from f330.
- **Breath:** f285–f292, room tone only (−46 dB).
- **Chord** f293: D6+F#6+A6 + 48 Hz sub + air. Pad D add9 (sine + triangle) at −28 dB, f300 → fades out by 13.4 s.
- **Follow bell** f330: partials 0.5/1/1.19/1.5/2/2.5/3 × D6, 1.8 s, with a clapper tik 60 ms later. Rings again at f345 (−4 dB) and f360 (−8 dB). E7 tink at f389.
- **Mix:**
  - bells peak ≈ −10 dBFS, clacks −8, ticks −30;
  - limiter at −1 dBTP;
  - −14 LUFS integrated, measured with ffmpeg ebur128 over 3 concatenated loops.
- **Deliverables:**
  - `reel.mp4`: the full mix. Recommended: publish as original audio named «Scopri AI – Sotto il coperchio».
  - `reel-foley.mp4`: foley, dings and bells only, no ticks, pad or riser. For when the owner adds a trending instrumental in the app (one not already in brand/musica-usata.md).
  - `reel-muto.mp4`: silent.
- **Optional, 5 minutes of the owner's time:** record on a phone a lid set down on a plate (×5), a lid rattling on a pot (×3) and a spoon tapping a glass (×5). They replace the synthetic clacks, chatter and ticks after cleaning (high-pass 80 Hz, de-noise, trim). The numpy dings and subs stay.
- **Sound off:** every sound has a visual twin: impact → shake, puff and type squash; ding → lid flight, flash and punch; chord → AI rising; bell → swing and clapper.

## 9. Loop
- The loop is a match on action. In f412–f419 the logo's lid falls from its second hop toward «AI». The cut lands on the clack: **f420 ≡ f0**, the photographed lid landing on the plate. The clack is sample 0 of the circular buffer.
- The two worlds share the palette, so the cut is a graphic match: blue field to blue set, white flat lid to white enamel lid.
- The text jumps from the end card to title A on the impact frame, which reads as an edit, not a glitch.
- The camera, push, steam and noise are pure functions of t.
- **Rewards on the second watch:**
  - the lid hopping on «AI» "is boiling again";
  - the tells under the rim predict the next dish;
  - the bell's clapper is the dot of the «i».
- **Checks:**
  - a strip of f414–f419 followed by f0–f5;
  - the audio wrap (|x[N−1] − x[0]| < −60 dBFS);
  - 3× concatenation watched on a phone.

## 10. Cover (C6), reel-copertina.jpg
- **Base:** `?cover=1` renders the **t = 0.40 s** state (closed lid at rest, no shake, no puff).
- **Additions:**
  - a T1 wisp at 35% escaping at the right rim end;
  - title A moved 34 px down (line tops 352 / 477);
  - logo-bianco **64 px tall** at (72, 250).
- **Output:** JPG at quality 92, 1080×1920.
- **Checks:**
  - in the 3:4 grid crop (y 240–1680): logo, title, lid and plate all inside;
  - as a 120 px thumbnail next to the 3 latest dark covers: the blue tile must stand out.
- Upload it as the Reel's cover.

## 11. Safe zones
- Text only between **y 230 and 1440**. Below y 1000, no text right of **x 900**. Nothing important in the bottom 420 px (Instagram's caption and audio).
- Checked per frame: `window.__textRects()` returns the DOM rects, and qa.py fails any out-of-zone box.
- **Measured layout:**

| Element | Box |
|---|---|
| Titles | x 72–814, y 318–568 |
| Kicker | x 72–754, y 240–297 |
| «Segui» | x 371–709, y 610–740 |
| Subline | x 315–765, y 1110–1222 |
| Lockup «AI» | right edge x 896, bottom y 1034 (graphic; within x ≤ 900) |

- The plate's right edge may pass under Instagram's buttons: it is image, not text. The flying lid passes behind the title.

## 12. DM kit
**What the follower gets** (`prompt-dm.txt`, sent by hand by the owner):
- two photos of their own name, their shop's name or their logo, served on a plate in the Reel's blue set: open, and under the white lid;
- optionally, where the app animates between a first and a last frame, a 4-second clip of the lid lifting.

It is honest: «il prompt da cui siamo partiti per le foto». The Reel's motion, sound and logo are ours, made with code, and the DM says so. It never says «questo video con un prompt».

**Text (Italian):**
```
Ciao! 👋 Ecco il prompt del Reel «Sotto il coperchio».
È il prompt da cui siamo partiti per le foto del Reel, in italiano. Il movimento invece l'abbiamo animato noi, con il codice: con questi passi fai la tua versione.

1️⃣ LA FOTO. Incollalo in ChatGPT o Gemini (vanno bene anche gratis) e cambia le parti tra [parentesi]:
«Foto still life da rivista di design, verticale 9:16, scattata con un obiettivo da 50 mm da circa 35 gradi sopra il tavolo, tutta a fuoco. Tutto il set è di carta opaca senza giunture, blu oltremare elettrico (#2340FF): un tavolo e, dietro, una parete dello stesso blu un po' più scura; la linea dove si incontrano è dritta, a circa metà della foto. Al centro del tavolo c'è un piatto bianco di porcellana con la tesa larga, che occupa quasi tutta la larghezza della foto. Nel fondo del piatto c'è la scritta "[IL TUO NOME]", fatta di [MATERIALE], in lettere grandi, pulite e arrotondate, rivolte verso di me e ben leggibili; la tesa del piatto resta pulita e tutto sta dentro il fondo del piatto. Una grande luce morbida e un piccolo faretto, tutti e due da in alto a sinistra, fanno ombre nette e corte verso destra, blu scuro sulla carta. Qualche briciola sul tavolo. In alto, solo la parete blu vuota. Deve sembrare una foto vera.»

[MATERIALE], scegline uno:
• pasta al nero di seppia appena cotta, lucida d'olio
• tubi al neon blu con il centro bianco
• zucchero a velo su una torta al cioccolato (la scritta su due righe)
• ceramica blu smaltata
Hai un logo? Caricalo e scrivi «il logo che ti ho caricato, fatto di [MATERIALE]» al posto della scritta.

2️⃣ IL COPERCHIO. Nella stessa chat:
«Ora la stessa foto, identica, con una campana da chef di smalto bianco satinato chiusa sul piatto: bassa e larga, tre volte più larga che alta, con il bordo arrotondato che sporge un po' ai lati, un filo blu sul bordo e un pomello piccolo a forma di pillola. Tutto il resto uguale.»
Così hai il prima e il dopo: due foto per un carosello o per le storie.

3️⃣ IL VIDEO (facoltativo). Solo se la tua app anima le foto e accetta un primo e un ultimo fotogramma:
«Primo fotogramma: la foto con il coperchio. Ultimo fotogramma: la foto senza. Il coperchio si alza dritto ed esce dall'alto, sale un filo di vapore, la camera resta ferma. Durata 4 secondi.»

💡 Consigli: i nomi corti vengono meglio (fino a 12 lettere); le frasi mettile su due righe. Controlla le lettere e, se una esce storta, scrivi «rifalla uguale, ma correggi la lettera …». Idee: il tuo nome, il tuo locale, «Auguri mamma», «Buon Natale, nonna», «Guarisci presto».

Se ti è stato utile, segui Scopri AI: prompt pronti e AI spiegata semplice.
```
(With line B chosen, the last line becomes «… segui Scopri AI: ogni giorno l'AI che funziona davvero».)

**Test plan** (rule 3, before the first DM; never mentioned on screen):
1. The owner runs prompt 1, then prompt 2 in the same chat, on **free ChatGPT** and **free Gemini** from Italy, with three inputs: «Leo» + pasta al nero; «Massimiliano» (12 letters) + neon; «Bar dell'Angolo» or «Niccolò» (apostrophe/accent) + zucchero a velo. That is 6 chats, ≈ 15 min. He sends the results.
2. Claude reviews at 100% with the §4 gate. To pass, the spelling must be right in ≥ 2 of 3 runs per tool, the set blue not violet, the plate in frame and the lid low and white.
3. If a check fails, rewrite the Italian wording once and re-test the failing case.
4. The video step is tested once on whatever app the owner has. If it is paid or unavailable, keep «facoltativo, dipende dall'app».
5. Save the final `prompt-dm.txt`, then send. Results go in note.md.

**Pinned comment** (`commento-fissato.txt`): «📩 Vuoi il tuo nome sotto il coperchio? Commenta «PROMPT» e ti mando il prompt in privato. Se non lo vedi, guarda tra le «Richieste» dei messaggi.»

**First hour:**
- Reply publicly to every «PROMPT» with varied words («Fatto, guarda nei messaggi 📩», «Mandato!»).
- Send the DMs by hand, a little after each comment.
- People who comment a name instead of «PROMPT» get the kit too.

## 13. Caption (`caption-reel.txt`; checked: ✅ CAPTION PRONTA · reel · prompt · 407 characters · first line 101)
```
🍝 Il tuo nome servito su un piatto: la foto la crea l'intelligenza artificiale, con ChatGPT o Gemini.
Nel Reel: pasta al nero, neon e zucchero a velo. Foto create con l'AI, animazione programmata da un'AI.
📥 Commenta «PROMPT» e ti mando in DM il prompt per farla con il tuo nome.
Che nome metteresti sotto il coperchio? Anche «Buon Natale, nonna» vale 🎄
#intelligenzaartificiale #chatgpt #gemini #prompt #ai
```
It is a prompt post, so it has no «Fonti». There is no «Seguici» in the caption: the follow is on screen.

**Publishing (the owner does it):**
- Turn on **«Info sull'AI»**.
- Upload the cover.
- Rename the original audio.
- Pin the comment.
- Post on 26/12 at 20:00 (never on 23/12).
- Pin the Reel to the top of the profile grid as the «who we are» video.

**note.md records:**
- the exception the owner asked for on 23/12: a motion Reel without a real video, against format/5-reel.md, with generated images against CLAUDE.md rule 4 and immagini-mac.md's Reel rule. Propose a permanent rule change only if the owner confirms;
- the image prompts, tools and seeds;
- the DM test results;
- the line A or B choice.

**fonti.md:** «Immagini create con [strumento del proprietario] e FLUX.3 [klein] (Draw Things, in locale) per vapore e sbuffi; logo ufficiale Scopri AI; animazione e suono in codice scritto da Claude.»

## 14. Order of work (two owner stops)
1. **Today:** request Draw Things P1–P3 (2 variants for P1), T1 (2) and T2. Prep. Build the scene with `?animatic=1`: Draw Things plates, the **flat logo-lid silhouette** as the lid, a code ellipse shadow, final type and timing, and draft sound. Render animatic.mp4, its contact sheet and the cover mock.
2. **Stop 1:** send the owner the animatic, the 4 owner prompts (P5 held back) and the DM test request, and ask him to choose line A or B.
3. The owner sends P1–P4 and the DM test results. Run the §4 gate; one retake at most per image.
4. Prep (registration, cut-out, shadow, masks). Swap the images into the scene. Final render, sound, encode, QA.
5. **Stop 2:** deliver reel.mp4, reel-b.mp4, reel-foley.mp4, reel-muto.mp4, the cover, the caption, the pinned comment, prompt-dm.txt, note.md and fonti.md. The owner publishes.

## 15. Acceptance criteria
- **File:** 1080×1920, 30 fps, exactly 420 frames (14.000 s), H.264 High, yuv420p, +faststart; AAC 48 kHz at 256 kb/s; −14 LUFS ±1, ≤ −1 dBTP.
- **Frame 0:** the impact is visible (shake, puff, type squash) and title A is fully legible. No fade from black.
- **Reveals:** the payoff comes at 1.50 s (< 2 s). Every reveal name is readable on a 390 px-wide phone preview.
- **Timing:**
  - titles A/B/C on screen for 4.0 / 2.5 / 2.5 s; kicker 2.5 s; «Segui» 3.2 s; subline 2.9 s;
  - type is static during holds.
- **Safe zones:** the QA script passes on every frame.
- **Fonts:** all checks pass (check() true; wdth ratio < 0.70).
- **Swaps invisible:** at f120 and f195 (rendered with `?debug=noshake`), the mean difference outside the lid alpha is < 2/255.
- **Lid:**
  - the photo lid never exceeds ±1.5°;
  - the flat lid hand-over is aligned within 4 px;
  - the reassembled logo equals logo-bianco.png within 1 px at G1;
  - the bell clapper is the real dot piece.
- **Palette:**
  - saturated photo pixels within hue 226–238°;
  - plate whites |a*|, |b*| ≤ 2;
  - no yellow outside the cake mask;
  - the flat field within ΔE 3 of foto-profilo.png at 5 sample points.
- **Images:** every owner and Draw Things image passes the §4 gate at 100%. Nothing looks plastic or rendered. No double domes.
- **Loop:** clean seam on the strip and the audio wrap; it feels continuous over 3× concatenation on a phone.
- **Muted test on a real phone:** the story reads without sound. The cover works in the 3:4 crop.
- **Caption:** caption_check.py reports PRONTA (reel, prompt).
- **DM kit:** the §12 test plan was done before the first DM.
- **note.md:** the exception, «Info sull'AI» and the seeds are recorded. Not posted on 23/12.

## 16. Risks
1. **Consistency of the owner's edits** (plate size, light, blue). Mitigations:
   - one chat, every edit made from P1;
   - ellipse registration plus colour transfer;
   - swaps only under the closed lid, inside the footprint.
   Budget one retake.
2. **Lettering** («Giulia», «Bar Sport», «Nonna Rosa»): regenerate. Never overlay flat type on a photo.
3. **Squid ink reads as burnt:** regenerate once. Otherwise use «long glossy black pasta strands shaped into the letters».
4. **Lid drift** (tall or hemispherical dome, chrome or plastic look): reject. Up to 8% vertical squash in code is allowed; beyond that, regenerate P4.
5. **White on white:** the lid and plate could merge on a phone. The cobalt rim edge and the crisp shadows separate them; check at phone size.
6. **Dirty cut-out:** P5 transparent PNG as a fallback, accepted only if it matches within 4 px.
7. **Neon spill** outside the swap ellipse would pop: it is drawn in code, and the generated neon has no cable.
8. **Resolution:** 1024 px sources sit near 1:1 at 1080. Push capped at 1.06. Grain helps.
9. **The morph reads as a swap:** the shapes are close by prompt design, and the dissolve lasts 2 frames inside posterize chaos and an 8 px shake. Fallback: hide the hand-off in the T2 puff.
10. **Pace for 60+ viewers:** if the phone test feels rushed, make a 16 s version (8 bars), adding 1 beat to each reveal hold.
11. **Tail length vs retention:** if the 48 h retention curve drops after 9 s, make a 12 s cut. Remove the f345/f360 rings and the bell's return, and let the bell fall straight onto «AI» as the loop hop. That cut gives the Segui card only ~1.2 s, so it is an emergency option only.
12. **Synthetic foley sounds cheap:** the owner's phone recordings replace it, or the owner uses reel-foley.mp4 / reel-muto.mp4 under an Instagram instrumental.
13. **House rules:**
    - format/5-reel.md (Reels only from real videos) and CLAUDE.md rule 4 (code-made images, no external generators) are set aside at the owner's explicit request of 23/12; record it in note.md;
    - photoreal AI images require «Info sull'AI».
14. **Visible watermark** (Gemini app): patch it with the paper colour or crop it inside the extension band.
15. **Violet drift of the generated blue:** the hue lock in the grade, verified by QA.
16. **DM logistics:**
    - DMs to non-followers land in «Richieste» (the pinned comment says so);
    - sending is manual and takes time;
    - free tools change their limits; the video step is optional.
17. **Comment confusion:** some people will comment their own name instead of «PROMPT». The owner sends the kit anyway.
18. **Keyword clash** with «RAGIONA»: post on a different day.
19. **«Ogni giorno» (line B)** is true only while the page posts daily; the owner confirms before choosing B.
20. **«Bar Sport»** is a generic bar name (also a famous book title). It shows no logo or real venue.
21. **Render:** SwiftShader can be slow. The animatic renders without sub-frames. If the fonts fall back, the checks abort the render.
22. **Mac asleep:** the Draw Things requests return code 2. Build the animatic with flat stand-in plates and tell the owner.
