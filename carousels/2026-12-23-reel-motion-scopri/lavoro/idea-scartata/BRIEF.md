# BRIEF — Motion graphics Reel for Scopri AI (@scopri__ai), 23/12/2026

## The ask (owner's words, Italian)
"Mi devi fare il più bel motion graphics da mettere su Instagram per la mia pagina scopri__ai!!! Deve essere magnifico,
diverso dal solito, non voglio il classico video che Claude fa agli altri utenti, e che attiri le persone a seguirmi
su Instagram!!! E per non farci mancare nulla, nella descrizione poi scrivo che se lo vogliono mi mettono un commento
al reel così io gli mando il prompt in DM."
Later: "le immagini in 3D che fai già con il codice, tipo in vetro e cromo, sono bruttine. O usi Draw Things, oppure
se ti serve un'immagine migliore o particolare, mi scrivi i prompt e te li fornisco poi io in chat."

So:
1. One Instagram Reel, pure motion graphics, magnificent and distinctive. Goal: make people FOLLOW @scopri__ai.
2. Caption CTA: "Commenta «PROMPT» e ti mando il prompt in DM" (allowed by CLAUDE.md: "Commenta «PAROLA» e ti mando …"
   when we really give something in private; the owner sends the DMs). The comment volume also boosts reach.
3. NO code-rendered 3D objects (no Three.js glass/chrome renders): the owner finds them ugly. Imagery comes from AI image
   generators (see "Image sources"), real brand assets (logo PNGs), or pure 2D graphic design/typography. Code is used
   for MOTION: compositing, camera moves on stills (2.5D parallax), transitions, shader effects on images (light, glow,
   displacement, grain, blur, chromatic aberration used with taste), kinetic typography, and sound design.

## Audience and platform
- Italians 20–70, curious, NOT technical. Phone, vertical. Many start with sound off: the story must work visually; the
  sound design must make it better when on.
- 1080×1920, 30 fps (60 only if it really matters), H.264. Length 8–20 s; shorter loops get rewatched (12–16 s is a good
  target). A seamless loop (last frame flows into the first) is a big plus: Instagram counts rewatches.
- Safe zones (repo rule): important text between y 230 and y 1440; below y 1000 keep text away from the right edge
  (x > 900, Instagram's buttons). The bottom ~420 px is covered by username/caption/audio.
- The profile grid shows Reels cropped to 3:4 (the centre 1080×1440): the cover frame must work there.
- The first frame and the first second decide everything: something must be visibly happening at frame 0.

## Brand (details in CLAUDE.md, brand/identita.md, .claude/skills/scopri-carousel/references/brand-scopri-ai.md)
- Name "Scopri AI" (always with the space; "AI" always uppercase). Slogan: "L'intelligenza artificiale che funziona
  davvero" / "L'AI che funziona davvero". Bio pillars: prompt pronti · news verificate · curiosità. Every news item has
  2 sources; prompts are checked (never SAY "provato/verificato" on screen).
- LOGO "Coperchio": the wordmark "Scopri AI" with "AI" in blue and a chef's cloche / pot lid LIFTING OFF the "AI",
  tilted about 16°. "Scoprire" literally = to take the lid off: the whole brand is a reveal. Files (transparent PNG,
  1538×600): brand/logo/ufficiale/logo-su-scuro.png (Scopri #F5F5F7, lid + AI #8595FF), logo-su-chiaro.png,
  logo-bianco.png; profile picture 1080×1080 foto-profilo.png (white lid + "AI" on a blue #2340FF field). The lid,
  upright, also reads as a notification bell ("attiva la campanella" = follow + notifications).
- Colours: near-black #0A0A0D, paper #F2F2F5, brand blue #2340FF (the ONLY accent), light blue #8595FF, soft white
  #F5F5F7, deep blue #0F26BD; glow gradient #6F52FF→#2340FF→#1F8EFF. NO yellow, NO gold.
- Font: Google Sans Flex ONLY (variable: wght 100–1000, wdth 25–151, opsz 6–144; verified loading from Google Fonts in
  headless Chromium). Signature: the keyword in a FILLED BLUE BOX #2340FF with white text. Sentence case (no all caps
  titles: that is a competitor's look). Short sentences, "tu", friendly, concrete, never hype.
- Never: emoji on the frames, fake claims, the competitors' look (all-caps meme captions, yellow), the old
  speech-bubble logo.

## What "the classic Claude video" looks like (AVOID)
Dark purple/indigo gradients, neon text fading in word by word, floating particle starfields, glassmorphism cards with
rounded corners and Inter, terminal/typing effects, neural-network nodes and lines, "AI brain" clichés, lens flares,
slow fades with no rhythm, centred text-only slides, rotating cubes, code-rendered plastic 3D. Also avoid generic
"AI slop" imagery (fantasy cities, glowing robots, cyborg faces): strong, minimal, editorial art direction instead.

## Image sources (no code-rendered 3D)
1. OWNER'S GENERATOR (best quality): we write prompts, the owner generates them (probably ChatGPT images or Google
   Gemini/Nano Banana) and sends the files in chat (they land in /mnt/user-data/uploads). Can do transparent PNG
   backgrounds (ChatGPT supports it), portrait 2:3 (1024×1536) or 9:16, consistent series by editing in the same chat.
   Costs the owner time: ask for few images (ideally ≤ 6), each with a clear purpose.
2. DRAW THINGS on the owner's Mac, automated: `python3 strumenti/immagine.py genera ...` (rules in
   routine/immagini-mac.md: English prose prompts of 100–250 words, one paragraph, medium first, positions, light
   direction, no negatives, no praise words). FLUX.3 [klein] 5.6B, ~1 min/image when the Mac is awake, formats up to
   768×1344 ("storia") or 1024×1280 ("post"); img2img edits with --base. Quality is decent, below the owner's tool;
   good for drafts, textures, backgrounds, alternatives. The Mac is on right now (radar list at 12:36 today).
3. Real brand assets: logo PNGs, profile picture. Real photos only if they show something real (not needed here).
Rules for AI images (routine/immagini-mac.md, CLAUDE.md rule 4): concepts only, never real people's faces; if an image
looks like a real photo, the owner turns on Instagram's "Info sull'AI" label.

## Motion toolkit (verified in this container)
- Headless Chromium (Playwright) renders an HTML page frame by frame: the page exposes renderFrame(t) and we screenshot
  1080×1920 at ~0.8 s/frame (WebGL2 via SwiftShader works for 2D shaders on textures; Canvas 2D; CSS transforms,
  filters, masks, blend modes; Google Sans Flex variable axes animated per frame). Everything deterministic.
- ffmpeg 6.1 (libx264, aac), Python numpy + PIL (no scipy) for procedural sound design (synthesised metal "ting" of a
  lid, whooshes, sub hits, risers) or a silent version for the owner to add trending music in the app.
- Supersampling / motion blur by averaging sub-frames are possible (slower).

## The DM prompt (what commenters receive)
Commenters get "the prompt". It must be honest and really work: they paste it into an AI (ChatGPT, Gemini, Claude…)
and get something like this video (for example with their own name, logo or product). It will be tested before
sending (CLAUDE.md rule 3, never said on screen). It can be a short kit (image prompt(s) + an animation prompt), but
it must be simple for a non-technical person. Never claim on screen or in the caption that this exact video came out of
"un solo prompt" unless that is literally true. "Fatto con l'AI" is true (the visuals come from AI generators and the
animation is code written by an AI).

## Folder for the final post
carousels/2026-12-23-reel-motion-scopri/ (reel.mp4, reel-copertina.jpg, caption-reel.txt, note.md, fonti.md,
prompt-dm.txt, sources). Scratch work: /tmp/claude-0/s/338458521755/scratchpad/motion/
