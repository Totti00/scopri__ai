# Video C · Manifesto «Scopri…» — a wall of little paper doors

**Idea.** "Scoprire" means to uncover. The screen is a wall of blue paper cut into 9 × 16 = 144 little square doors (120 × 120 px each). «Scopri» is printed big across the doors and never moves; on every beat the doors flip open like a wave and uncover the end of the sentence and a big black-and-white cut-out, like a picture cut from a 1960s magazine with scissors, that pops out of the wall. A paper split-flap machine, an advent calendar gone wild, a graphic poster that keeps changing. At the end all 144 doors flip like a stadium wave and become pixels that draw the pot lid of the logo; the real logo snaps in; «Segui».

**Feeling:** punchy, funny, elegant; Swiss poster + vintage collage + paper mechanics. Perfectly on the beat. Every page must be a poster you would hang on a wall.

## Pictures (`c-manifesto/assets/`)
Black-and-white cut-outs with transparent background, made from the Mac's images: cane-robot, piccione, coniglio, lente, lumaca, mano (hand lifting the lid). `STATO.json` says which are there; the owner may send better versions with the same names while you work, so keep positions and pivots in `c-manifesto/pages.json` and never hard-code sizes. The raw images are in `c-manifesto/assets/raw/`; `tools/ritaglia.py` makes the alpha. You own the finishing: crisp black/white contrast, a visible printed halftone/grain that looks like a real magazine (dots big enough to survive Instagram's compression, ≈ 6–8 px, only in the mid-tones), an irregular white scissor border (short straight cuts, 12–18 px), a soft paper shadow.

## Timeline: 432 frames = 14.4 s, 100 BPM, 1 beat = 18 frames (`timeline.json`)
| page | frames | background / type | sentence | picture |
|---|---|---|---|---|
| P0 | 0–72 | blue wall, cream type | «Scopri / cosa c’è / qui [dietro].» | the wall is closed; one bigger door (2×2 or 3×3 cells) in the lower middle shakes: someone knocks from inside (f0, f8, f36, f44); at f18 it opens a crack and the pigeon's head peeks out, looks left and right, goes back in; f54 silence; f64 everything trembles |
| P1 | 72–108 | paper #F2F2F5, near-black type | «Scopri / le [novità].» | robot dog trotting in with the newspaper |
| P2 | 108–144 | blue, cream type | «Scopri / le cose / [assurde].» | pigeon in sneakers, huge, walking like a model |
| P3 | 144–180 | near-black, cream type | «Scopri / i [trucchi].» | rabbit popping out of the laptop, keys flying |
| P4 | 180–216 | paper, near-black type | «Scopri / cosa è / [vero].» | hand with the magnifying glass and the giant eye: the lens passes over «vero» and really magnifies it |
| P5 | 216–252 | blue, cream type | «Scopri / [prima] / degli altri.» | rocket snail crossing the screen; its wind blows the doors open behind it |
| storm | 252–288 | blue/paper/black waves | — | all doors flip in fast crossing waves, glimpses of all the pictures, then the doors become pixels: white on blue they draw the logo's lid |
| P6 | 288–414 | blue #2340FF, logo white | logo «Scopri AI» (real), sign [Segui], line «Ogni giorno l’AI che funziona davvero.» | f288 the crisp logo snaps in on the beat with its lid dropping at 16°; the gloved hand may bring the lid; f306 «Segui» box lands (≥110 px); f324 line (≥46 px, two lines); f342 and f360 the lid rings like a bell |
| back | 414–432 | — | — | the doors flip back to the closed blue wall: f432 ≡ f0 |
Door waves last ≈ 12–14 frames, start ≈ 5–6 frames before the beat so that most doors land on the beat; a different pattern every time (from the left, from the centre, diagonal, checkerboard, behind the snail). Pictures pop out right after (scale 0.3 → 1.08 → 1, a small rotation), then live "on threes" (2–3 slightly different angles, like stop-motion collage) with one clear funny action each. Text is fully readable ≈ 4 frames after the beat and stays still.

## Craft notes
1. **Doors:** flat squares of paper hinged on one side (perspective is only a 2D projection, no 3D engine look): front = old page, back/inside = new page; paper thickness, fold highlight, cast shadow on the wall, tiny random timing offsets and a small bounce when they close. Cut lines are thin and always slightly visible, even through the letters. At rest the wall must look like a beautiful sheet of paper with fine cuts, not like a bathroom or a pixel grid.
2. **Type as poster:** «Scopri» fixed at the top left (x 60, y ≈ 235–430), as large as possible; the following lines justified to strong widths by playing with the wdth and wght axes (all lines within x 60–1020 above y 1000). Keyword in its box. Baselines never move between pages.
3. **Composition:** pictures are BIG (700–1100 px), overlap the type slightly on purpose (in front of it, never hiding a letter that is needed), break out of the frame, cast shadows. Lower 2/3 of the frame.
4. **Texture:** real paper feel (fibres, faint print misregistration of 1–2 px, slightly uneven ink), but colours stay the brand's.
5. **Second-watch rewards:** the pigeon of P0 returns in P2; tiny doors open by themselves in the background with an eye or a sneaker inside.
6. The first frame must work as a poster and as a cover: closed wall, big sentence, a door ajar with something looking at you.
