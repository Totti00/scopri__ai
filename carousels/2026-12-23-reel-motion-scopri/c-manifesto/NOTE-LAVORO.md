# Video C · stato del lavoro (seconda versione, 23/12 sera)
- `index.html` + `type.js` (manifesti e carta), `gl.js` (WebGL2: muro, porte, ombre, ritagli, lente con palpebre di carta, sfocatura in luce lineare), `scene.js` (tempi, porte, personaggi, coperchio, insegna, chiusura).
- `timeline.json` = tutti i tempi (fotogrammi); `pages.json` = testi, colori, posizioni e scale. `assets/cut/` = ritagli finiti: `python3 prepara-ritagli.py [nome]` se cambia un'immagine in `assets/` (se cambia `mano.png` o `lumaca.png` rivedere i poligoni di taglio nello script).
- Se cambiano i tempi o le porte: 1) `NODE_PATH=$(npm root -g) node porte.cjs` (scrive `porte.json`, l'istante di ogni porta) 2) `python3 ../audio/c.py`.
- Prove: `node render.cjs <cartella> "0-431:6" jpg "sub=1"` (senza `sub` = sfocatura piena, 24 campioni).
- Struttura: P4 («vero») dura tre movimenti (180-234), P5 234-270, mano col coperchio 270-282, il coperchio diventa bianco e vola sul logo (288); «Segui» e' la porta piu' grande, si alza da sotto (300-306) e scopre la frase; poi coniglio 324, cane 333, piccione 342, guardano «Segui» 360, il piccione si gira 378, si chiude a 404.
- Finale: `../prototipo-c.mp4`, copertina `../prototipo-c-copertina.jpg` (fotogramma 0 spostato in basso di 60 px per il taglio della griglia).
- La prima versione (codice, suono, anteprima) sta in `/tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-c/backup-v1/` (temporanea).
