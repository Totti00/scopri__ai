# Suono dei due Reel · stato
- `synth.py` libreria (strumenti, carta, aria, riverbero, limiter, misure). `a.py` e `c.py` sono le partiture: leggono `../a-zoom/timeline.json` e `../c-manifesto/timeline.json`, quindi **se una timeline cambia basta rilanciarle** (`python3 a.py`, `python3 c.py`, circa 12 s l'una).
- Escono: `a.wav`, `c.wav` (mix pieno), `*-effetti.wav` (solo effetti, per quando il proprietario mette un brano di tendenza), `*-report.json` (misure).
- Equilibrio fra gruppi: in `a.py` la sezione MISSAGGIO, in `c.py` la riga `G = dict(...)` (dB).
- Video C: `wave_doors()` in `c.py` e' la copia di `buildWave()`/`delay()` di `c-manifesto/scene.js` (stesso hash, stesso ordine delle onde: waves, storm, riga del testo, back_wave). Se la pagina cambia quelle formule, `D_FLAP` o `CONTACT`, aggiornarla. I gesti (zampe, passi, molla, lente a f189, lumaca da sinistra a destra, porta grande che si chiude a f53, piccione a f368-409) seguono `scene.js` del 23/12 ore 17:13.
- Verificato solo con misure e spettrogrammi, mai ascoltato: serve un ascolto umano.
- 23/12 sera, video C: `c.py` non copia piu' le formule delle porte, legge `../c-manifesto/porte.json` (lo scrive `c-manifesto/porte.cjs`). Pagina P4 di tre movimenti, tempesta di uno; tempi di lente, lumaca, insegna e chiusura letti da `timeline.json`.
