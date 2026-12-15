# Meta ricostruisce dal cervello i film visti dai volontari — STILE TWEET (BOZZA del 15/12/2026)

_Rubrica: news lampo. Notizia n. 2 del menu di `notizie/2026-12-15.md`. Titolo scelto: b) "Un'AI può vedere / *cosa stai guardando*?". Schema: scoperte. Stile: tweet (preferenza del proprietario)._

_File del carosello: `carosello.json` (copertina + 4 slide interne + chiusura = 6 slide) e `carosello-b/c/d/e.json` (solo copertina). Si chiamano "carosello" e non "tweet" perché `tweet.json` e `tweet-b.json` in questa cartella sono del Reel (costruttore del Reel). Resi con `python3 strumenti/tweet.py carosello.json --anteprima` → `exports/slide-01…06.png`, `exports/contact-sheet.jpg`, `exports/copertina-b…e.png`. In finale: `python3 strumenti/tweet.py carosello.json` (slide 1–5 diventano MP4: sono tutte dal video)._

**Media:** un solo video vero, il post di Jean-Rémi King (Meta, 10/12), `media/meta-cervello-film.mp4` (2:11, 1080×1080, a colori). Per la copertina ne ho ricavato `media/copertina-affiancate.mp4` (0:17,4–0:22,6): le due inquadrature del video (scena vera con l'icona TV, ricostruzione con l'icona del cervello) messe **una accanto all'altra** invece che una sopra l'altra, perché nella copertina tweet la metà bassa finisce nello sfumato nero e la ricostruzione non si vedrebbe (prova: `copertina-e`).

### 01 — Copertina
- **Titolo (2 righe, maiuscolo):** UN'AI PUÒ VEDERE / *COSA STAI GUARDANDO*?
- **Media:** `media/copertina-affiancate.mp4`: a sinistra Rachel nella scena vera di Friends, a destra la scena ricostruita dal cervello.

### 02 — COSA HA FATTO L'AI
- **Testo:** Un'AI di Meta ha ricostruito la scena di Friends che un volontario stava guardando. *Solo dall'attività* del suo cervello.
- **Media:** video 0:06–0:16: sopra la scena vera, sotto quella ricostruita, a destra il cervello con le frecce "Participant watches" / "Brain decoding" (Joey, poi la scena al microfono). Ritaglio solo del nero sopra e sotto.

### 03 — ANCHE LE BATTUTE (la scoperta più forte)
- **Testo:** Ha ricostruito anche il suono e *il testo dei dialoghi*. Sopra la battuta vera, sotto quella uscita dal cervello: parole diverse, stesso senso.
- **Media:** video 1:19,5–1:23: la battuta vera ("You know that girl from the Greek restaurant… She drives me crazy") e quella ricostruita ("Remember that girl you met in the park?… she turns out to be a little crazy"). In inglese: il testo della slide spiega cosa si vede.

### 04 — COME CI È RIUSCITA
- **Testo:** 4 volontari hanno guardato circa *63 ore* di film e serie dentro una risonanza magnetica. Così l'AI ha imparato a collegare il cervello a immagini, suoni e parole.
- **Media:** video 0:57–1:03, intero: la macchina della risonanza e i 4 cervelli ("4 volunteers each watched 63 h…").

### 05 — I LIMITI
- **Testo:** Non legge i pensieri: ricostruisce cosa vedi e senti, in modo *approssimativo*. Ogni cervello è diverso, servono ore di risonanza a persona. Lo studio non è ancora revisionato.
- **Media:** video 1:39–1:44, intero: il grafico "Each brain is unique" (96% con il proprio decodificatore, 73% con quello di un'altra persona).

### 06 — Chiusura
- **Profilo grande:** foto profilo, «Scopri AI», «@scopri__ai»
- **Titolo:** CONOSCI UN / *FAN DI FRIENDS*?
- **Pulsante:** 📩 Mandalo a chi ama Friends (niente riga sotto)
- **In fondo:** 🔔 Seguici per non perdere le prossime notizie
- Alternativa (non resa): "Conosci chi ama *la scienza*?" · "📩 Mandalo a chi ama la scienza"

### Copertine alternative
- **slide-01** (`carosello.json`): UN'AI PUÒ VEDERE / *COSA STAI GUARDANDO*? · scena vera e ricostruzione affiancate (Rachel)
- **copertina-b**: L'AI RIVEDE LA SCENA / *DAL LORO CERVELLO* (titolo a del menu) · stesse immagini
- **copertina-c**: titolo scelto · seconda idea di video (1:58–2:06, la scena di gruppo che balla). Più debole: la ricostruzione sotto finisce nello sfumato e in alto si legge "Brain Perception Decoder".
- **copertina-d**: 30 SECONDI DI CERVELLO, / 30 SECONDI DI *FILM* (titolo c del menu) · immagini affiancate
- **copertina-e**: titolo scelto · il video com'è (una sopra l'altra, 0:17,5): la ricostruzione si vede poco per lo sfumato. Solo per confronto.

### Caption (stile tweet, `caption_check.py --stile tweet --tipo notizia`: CAPTION PRONTA, 747 caratteri, 5 hashtag)
```
🧠🎬 Meta ha creato un'intelligenza artificiale che ricostruisce le scene di un film leggendo solo l'attività del cervello.

Quattro volontari hanno guardato circa 63 ore di film e serie, tra cui Friends, dentro una risonanza magnetica. Da 30 secondi di attività del cervello, l'AI di Meta ricostruisce 30 secondi di immagini, suoni e dialoghi.

Il risultato è approssimativo: coglie il senso della scena, non i dettagli. Gli esempi sono già calcolati, niente in diretta, e lo studio non è ancora revisionato.

Meta pensa ai pazienti che escono dal coma: capire cosa percepiscono.

Tu cosa ne pensi? 🤔💬

Fonti: Meta (Brain Perception Decoder), Barron's

📩 Mandalo a chi ama Friends

#intelligenzaartificiale #meta #neuroscienze #cervello #tecnologia
```

### Hook alternativi
- UN'AI PUÒ VEDERE *COSA STAI GUARDANDO*? (scelto, slide-01)
- L'AI RIVEDE LA SCENA *DAL LORO CERVELLO* (copertina-b)
- 30 SECONDI DI CERVELLO, 30 SECONDI DI *FILM* (copertina-d)
- non resi: "QUESTA SCENA L'HA LETTA DA UNA *RISONANZA*" · "NON SOLO IMMAGINI: HA RICOSTRUITO *I DIALOGHI*"
- scartati dal menu: "l'AI legge i pensieri", "ricostruisce fedelmente", "legge i tuoi ricordi" (falsi)

### Note sui contenuti (cautele)
- Studio **non ancora revisionato** ("Manuscript" nel repository Meta): detto sulla slide 5 e in caption.
- Ricostruzioni **approssimative**, esempi **già calcolati**, niente lettura in diretta: slide 5 e caption. Mai "legge i pensieri", mai "fedelmente" (la frase di Alexandr Wang è contestata).
- 63 ore: il numero del video ufficiale (le testate dicono 63–65).
- "Ogni cervello è diverso": dal grafico ufficiale (96% contro 73%).
- Uso futuro (pazienti che escono dal coma): è un'ipotesi di Meta, solo in caption ("Meta pensa ai…").
- Il video contiene spezzoni di Friends e di un film: clip ufficiali, rischio rimozione già accettato. La demo online non si registra (condizioni d'uso). Jean-Rémi King e Meta solo in Fonti.
- Seconda fonte Barron's (11/12): non nella lista di `fonti.md`, testata seria del gruppo Dow Jones (vedi analisi).

### Fonti
- Meta, repository ufficiale https://github.com/facebookresearch/brain-perception-decoder (articolo "Brain Perception Decoder…", Careil … King, 2026, manoscritto)
- Meta, demo ufficiale https://aidemos.atmeta.com/brain-perception-decoder/
- Jean-Rémi King (Meta) su X, 10/12 https://x.com/JeanRemiKing/status/2130973845553090665 (video, da https://api.fxtwitter.com/JeanRemiKing/status/2130973845553090665)
- Alexandr Wang su X, 10/12 https://x.com/alexandr_wang/status/2131075842063425869
- Barron's, 11/12: "Meta Unveils AI That Reconstructs Video and Dialogue From Brain Scans" · NDTV 11/12 · The Rundown 14/12
