# Cambio di copertina (15/12/2026, dopo la consegna)
- Il proprietario ha mandato un'immagine sua e ha chiesto di rifare la copertina d con quella. Ora la **slide 1 è la nuova d** (titolo «27 SENTENZE A TORINO: / CHI LE HA SCRITTE / *DAVVERO*?» + l'illustrazione di ChatGPT giudice a Torino); la copertina 3D di prima resta come `exports/copertina-f.png`.
- L'immagine è fatta con l'AI ma è chiaramente un'illustrazione (non sembra una foto e non c'è una persona vera): l'etichetta «Info sull'AI» di Instagram non è obbligatoria, si può attivare per trasparenza.
- La targa dice «Tribunale di Torino»: la giudice era della **Corte d'appello** di Torino (che sta nello stesso Palazzo di Giustizia). La slide 2 lo scrive giusto; la targa nella copertina è sfumata e piccola.
- Testo alternativo della slide 1 aggiornato in `publish.json`; pacchetto rifatto con `publish-pack.py`.

# Note — Il Csm censura una giudice di Torino per ChatGPT (finale, 15/12/2026)

## Correzioni del proprietario applicate
1. Titolo scelto: «27 SENTENZE A TORINO: / CHI LE HA SCRITTE / *DAVVERO*?» (3 righe come nella bozza approvata: in `tweet.json` c'è uno spazio unificatore tra «CHI» e «LE», altrimenti il programma metteva «CHI» in fondo alla prima riga).
2. Immagine «ChatGPT vestito da giudice» fatta col codice: **è venuta bene ed è la slide-01** (copertina f). La copertina d (Palazzo dei Marescialli) è pronta in alternativa: `exports/copertina-d.png`.

## Come è fatta la copertina f
- Oggetto 3D nello stile vetro e cromo della skill: il simbolo di ChatGPT estruso in **cromo** su un disco di **vetro**, il **tocco nero** dei magistrati con due galloni di cromo, la **toga nera** con i cordoni di cromo e il **martelletto** (testa di cromo con fasce e manico di vetro blu). Fondo nero con alone blu `#2340FF`. Niente persone vere, niente generatori esterni.
- Sorgenti in `media/sorgenti-3d/`: `render-giudice.html` (copia del renderer `assets/3d/render-3d.html` con l'oggetto nuovo `giudice`), `render.cjs` (lo rende con Playwright), `fondo.py` (alone e formato 1080×900), `giudice@2x.png` (render trasparente), `chatgpt-logo-commons.svg`. Il renderer della skill non è stato toccato: se il proprietario vuole l'oggetto in libreria, si copia il builder `giudice()` in `OBJECTS`.
- Perché la f e non la d: (a) in miniatura si capisce subito la storia (ChatGPT con tocco e martelletto = l'AI che fa il giudice) e il simbolo si riconosce; (b) con la d la stessa foto del Palazzo dei Marescialli compariva due volte (copertina e slide 4); (c) la foto della d è un palazzo beige in pieno giorno, nella griglia si nota meno.
- Cautela: la copertina è un'**illustrazione di un concetto**, non dice che i fatti sono provati; il titolo resta una domanda e le slide usano «secondo l'accusa». Il simbolo di ChatGPT è un marchio di OpenAI: uso solo per raccontare la notizia (come la scintilla di Claude in post precedenti). Non è un fotomontaggio di persone, quindi niente etichetta «Fotomontaggio» né «Info sull'AI» (non è fatta con un'AI generativa).

## Dubbi rimasti
- Le 27 sentenze sono l'accusa; il Csm ha accolto 2 capi su 4. Il collegamento «precedente inventato → ChatGPT» è dell'accusa (ANSA). Tutto scritto al condizionale o con «secondo l'accusa».
- Contro la decisione si può ricorrere in Cassazione: non lo scriviamo (non sappiamo se lo farà).
- Caption: l'invito ora è identico al pulsante della chiusura («📩 Mandalo a chi copia da ChatGPT»): nella bozza c'era anche «senza controllare», tolto per farli uguali (`format/6-stile-tweet.md`).
- Nessun video: tutte le slide sono PNG, niente MP4 e niente Reel.

## Musica consigliata
Solo strumentali, mai usate prima (controllato `brand/musica-usata.md` e le note dei post precedenti), artisti diversi dall'ultimo post:
1. **Clint Mansell – Lux Aeterna** (strumentale; tesa e solenne, aria da aula di tribunale).
2. **Kiasmos – Blurred** (strumentale; elettronica minimale e pulsante, lascia leggere le slide).
3. **Max Richter – On the Nature of Daylight** (strumentale, archi; più seria e calma, se si vuole un tono riflessivo).

## Orari consigliati
- Martedì 15/12/2026 alle **18:30–19:30** (la notizia è di ieri sera: meglio oggi); in alternativa alle **12:30–13:30**.
