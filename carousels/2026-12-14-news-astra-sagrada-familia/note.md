# Note — Reel GPT-6.3 Astra e la Sagrada Família (finale, 14/12/2026)

- Solo Reel, niente carosello. Uscita consigliata: oggi lunedì 14/12 alle 20:00, con l'audio originale del video.
- **Attivare l'etichetta "Info sull'AI" di Instagram**: il video è una ricostruzione fatta con l'AI, non un filmato storico.
- Le "20 ore" sono il racconto dell'autore (post su X: "over the course of 20 hours"), non un dato verificato.
- Il finale del video (da ~98 s, scritta "Completion") è la chiesa come potrebbe essere una volta finita, non com'è oggi.
- Il titolo esatto del proprietario ("GPT-6.3 Astra ha ricostruito / la Sagrada Família") nel Reel classico non sta in 2 righe a 100 px (reel.py dice "3 righe"): nel classico è diventato "GPT-6.3 Astra rifà / la Sagrada Família"; la frase esatta è nel testo del tweet A.
- Video: 1080p dal post originale (media/sagrada-familia.mp4, 120 s). Momenti: A 72–96 s (torri, stella, leone, gru), B 96–115 s (ultima torre, 144 anni dopo, fuochi d'artificio, vista finale).
- Nel video ci sono piccole scritte dell'autore in alto a sinistra (anni, "Completion"): lasciate, sono parte della ricostruzione.

## Finale (14/12/2026)
- Versione approvata: **Tweet A** (`tweet.json`, video 72–96 s, 24 s, copertina a 11,5 s: la stella illuminata). Fatta con `strumenti/tweet.py`, senza modifiche.
- File: `reel.mp4` (24 s, 1080x1920, con l'audio originale, ~16 MB), `reel-completo.mp4` (video intero di 120 s, ricompresso a ~27 MB per stare sotto i 30 MB), `reel-copertina.jpg`.
- Caption: `caption-reel.txt`, controllata con `caption_check.py --stile tweet --formato reel`: CAPTION PRONTA.
- **Promemoria: attivare l'etichetta "Info sull'AI"** prima di pubblicare (Impostazioni avanzate → "Info sull'AI"): il video è una ricostruzione fatta con l'AI, non un filmato vero.

## Musica consigliata
- **Prima scelta: l'audio originale del video** (c'è, ed è parte del lavoro dell'autore; il Reel lo tiene già).
- Se il proprietario preferisce un brano dalla libreria di Instagram (strumentale, mai usato, parte dal punto più energico; umore "meraviglia", da film):
  1. Hans Zimmer – Time (dal crescendo)
  2. Ludovico Einaudi – Experience (dal punto in cui entrano gli archi)
  3. Two Steps From Hell – Heart of Courage (dal ritornello)
- Il brano scelto va scritto in `brand/musica-usata.md`.

## Musica usata
- da confermare
