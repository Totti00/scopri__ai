# Note — Reel "anime di samurai fatto con Kling e Claude" (17/12/2026, finale)

Solo Reel in stile tweet, niente carosello. Arrivato dal radar con il «vai» del proprietario (bozza saltata, `routine/radar-virali.md` punto 4).

## Il Reel
- `tweet.json`: testo «Un anime di samurai fatto con Kling e Claude. Il regista non ha mai aperto il montaggio: *solo note vocali*.» (3 righe).
- `reel.mp4`: **18,3–31,9 s** del video (13,6 s, audio originale): il duello nella neve, dal primo fotogramma (samurai accovacciato e demone sulla porta) fino al demone che brucia.
  - Il regista aveva indicato 0–25 s. Ho spostato l'inizio a 18,3 perché da 0 a 18 s ci sono il cammino nella neve (inizio lento) e la scena della ragazza **decapitata** (testa a terra, schizzi di sangue, 6–18 s): è il gancio voluto dall'autore, ma su Instagram rischia il limite ai contenuti violenti. Il duello nella neve ha solo un po' di sangue stilizzato a terra. Se il proprietario preferisce partire da 0, basta togliere `inizio`/`durata` o cambiarli in `tweet.json` e rilanciare `python3 strumenti/tweet.py <cartella>/tweet.json`.
- `"adatta": "contain"`: il video (più largo del 16:9) si vede **intero**, con una fascia nera sottile sopra e sotto nella finestra; niente tagli ai lati.
- `reel-completo.mp4`: video intero di 263 s (fuori da GitHub). Momenti alternativi: 95–105 s (lanterne), 175–192 s (demoni con gli occhi rossi, salto tra le fiamme, cerchio di fuoco e folla).
- `reel-copertina.jpg`: fotogramma a **189,35 s** del video intero (la samurai tra le fiamme), preso a mano da `reel-completo.mp4` perché `tweet.py` prende la copertina solo dentro il pezzo tagliato. Alternativa `reel-copertina-b.jpg` a 182,0 s (demoni con gli occhi rossi). Su Instagram si carica come copertina da rullino.
- «🔔 Segui Scopri AI» sotto il video, messo da `tweet.py`.

## Dubbi
- **Una sola fonte**: solo il post di PJ Ace (e il suo thread), nessuna testata. Per questo in caption «Lo racconta un creator», mai come fatto accertato. Il "10 volte più veloce" è una frase dell'autore, non un dato; anche i "2 giorni" sono parole sue (non messi in caption, per accorciarla).
- **Scritta "HIGGSFIELD · KLING 4.5"** fissa in alto a destra: non tagliata (le immagini si vedono intere). Il regista **lavora per Higgsfield** (lo scrive PJ Ace): in pratica è una produzione di Higgsfield, cioè anche una pubblicità del loro servizio. PJ Ace scrive «This isn't a paid post», ma **potrebbe comunque essere una collaborazione pagata** o una promozione: in caption si dice in modo neutro che i programmi sono a pagamento e che il regista è di Higgsfield. Decide il proprietario se va bene.
- **Nome del regista trovato**: Shakhnazar Borboev ("Shaq"), di Higgsfield; produttori Dimash Amurbek e Dosymzhan Begaidarov (thread di PJ Ace). In caption solo in "Fonti".
- Violenza: anche il pezzo scelto ha un demone con artigli e un colpo di spada; niente sangue in primo piano.
- Gli anime di Kling 4.5 erano già stati proposti come Reel il 15/12 (non pubblicati): argomento non ancora uscito.

## Caption
`caption-reel.txt`: ✅ CAPTION PRONTA (449 caratteri, 5 hashtag, `--stile tweet --formato reel`).

## Uscita
Oggi 17/12 alle 20:00. Audio: l'originale del video (voci giapponesi e musica): non serve aggiungere musica. Se il proprietario la vuole comunque, strumentale da film epico/giapponese, a volume basso, controllando `brand/musica-usata.md`.
