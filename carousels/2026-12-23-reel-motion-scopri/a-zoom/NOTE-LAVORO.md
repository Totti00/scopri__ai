# Video A — stato del lavoro
- `index.html` carica `shaders.js` (GLSL: mondi, varchi, grana), `mondi.js` (vita di ogni mondo: parti, occhi, luci, varchi), `scritte.js` (titoli, logo, cartello di carta), `motore.js` (camera, composizione, motion blur interno). `worlds.json` = misure, `timeline.json` = eventi.
- `lavoro/prepara-asset.py` rifa `assets/gen/` (cielo senza Luna, calzino, maschere delle parti, profondità, carta blu infinita).
- Render: `lavoro/completo.sh <cartella> [intervallo]` (riprende da dove era), poi `lavoro/codifica.sh <cartella> <out.mp4> ../audio/a.wav`. Fotogrammi singoli: `node lavoro/render.cjs <cartella> --frames 0,52,100-120:4 [--sub 1]`; provino: `python3 lavoro/foglio.py <cartella> out.jpg colonne larghezza fotogrammi`.
- Fotogrammi e anteprima: /tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-a/ (`f/`, `anteprima.mp4`).
- Stato: tutti i mondi, varchi, titoli e finale sono fatti e renderizzati (512 fotogrammi). Audio dell'anteprima: `../audio/a.wav`.
- Manopole utili: spinta della camera `rate` e `see` in `worlds.json`; curva del tuffo `EASE` e assestamento `settle` in `motore.js`; ampiezza dei movimenti in `mondi.js` (gradi, in `part(...)`); posizione di logo, cartello e sottotitolo in `LOGO`, `SIGN`, `SUB` in `scritte.js`; otturatore `sh_`, sotto-fotogrammi in `subs()`.

## Secondo giro (regia finale, 23/12 sera)
- `lavoro/rifinitura.py` (dopo `prepara-asset.py`): braccia ritagliate rigide, lastre senza braccio, bordi laterali quieti (`*-ext.jpg`), carta blu senza taglio d'ombra, Luna senza zampe, occhi chiusi puliti, ritocchi w4/w5.
- `mondi.js`: `MOON` = pose della Luna tirata/lanciata; `bob`, `raise`, `beat` = danza e salto del robot (f448, `end.jump` in timeline.json).
- `motore.js`: zoom sempre in avanti (`EASE`, `settle`), `moveOf` + shader `copy` = scia piena dell'otturatore, `limb` = arti rigidi. `lavoro/misura.cjs` controlla che lo zoom non torni mai indietro.
- Fotogrammi finali: /tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-a/F ; finale: ../prototipo-a.mp4 (`lavoro/codifica.sh`).

## Ultimo ritocco (23/12/2026, sera)
- L'allargamento dell'inquadratura prima del coperchio (f365–388) ora parte morbido: `camera()` in `motore.js`, riga `place2`.
- `prototipo-a.mp4` è codificato con CRF 20 (24 MB): da vicino è uguale al CRF 17 (83 MB).
