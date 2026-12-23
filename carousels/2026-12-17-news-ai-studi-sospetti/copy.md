# Un'AI scova 500 studi con numeri sospetti, c'è anche un Nobel — STILE TWEET (FINALE del 17/12/2026, approvato)

_Scelta del proprietario: notizia 1 di `notizie/2026-12-17.md`, titolo c, schema **storia**, stile **tweet**. Invito: 📩 Mandalo a … · Niente Reel (nessun video)._
_File: `tweet.json` (copertina + 4 slide interne + chiusura) → `exports/slide-01…06.png`, `exports/contact-sheet.jpg`. Copertine alternative: `tweet-b.json` … `tweet-e.json` → `exports/copertina-b…e.png`._

**In una frase:** Blacklight, una società che controlla gli studi con l'AI, ha passato al setaccio più di un milione di articoli scientifici e ne ha segnalati 500 con numeri identici a quelli di un generatore di numeri casuali. Tra questi uno studio su Nature (20 maggio 2026) del laboratorio del Nobel David Baker, che ha chiesto scusa e ha rifatto le misure. Errore o frode non si sa.

### 01 — Copertina (copertina e, frase cambiata dal proprietario il 17/12)
- **Titolo (3 righe, maiuscolo):** UN'AI HA LETTO 1 MILIONE / DI STUDI: 500 SOSPETTI, / TRA CUI *UN NOBEL* (il proprietario aveva scritto «milioni»: la fonte dice «più di un milione», e «un milione» in lettere non ci sta in 3 righe)
- **Media:** foto vera di David Baker (Wikimedia Commons, «David Baker at UW in 2026 03.jpg», Cmichel67, CC BY-SA 4.0), a colori, volto nella parte alta.

### 02 — UNO STUDIO SU *NATURE*
- **Testo:** Maggio 2026: il laboratorio di David Baker, premio Nobel per la chimica nel 2024, pubblica uno studio su minuscole «gabbie» fatte di proteine. Lo firmano in 24.
- **Media:** screenshot nostro della pagina dell'articolo su nature.com (titolo, data 20 May 2026, i 24 autori; il nome di David Baker evidenziato in lilla).
- Collegamento con la copertina: la copertina dice «Nature, maggio 2026» e «premio Nobel», la slide dice chi è e quale studio.

### 03 — UN'AI SCOVA I *NUMERI SOSPETTI* (il più forte)
- **Testo:** Ha controllato le misure di un grafico: quasi 450 numeri sono identici a quelli di un comune generatore di numeri casuali. Sembrano tirati a sorte, non misurati.
- **Media:** confronto. A sinistra la figura 2d pubblicata su Nature; a destra la stessa misura rifatta a mano dal laboratorio Baker (sito IPD, 14/12). Sotto: «**Prima:** pubblicato» / «**Dopo:** rimisurato».

### 04 — IL NOBEL *CHIEDE SCUSA*
- **Testo:** «Sono molto preoccupato. Chiedo scusa ai lettori e alla rivista», scrive Baker. Ringrazia chi ha trovato l'errore e rifà le misure.
- **Media:** screenshot nostro della dichiarazione di Baker sul sito dell'Institute for Protein Design (12/12), con le due frasi evidenziate.

### 05 — ALTRI *500 STUDI* SEGNALATI
- **Testo:** L'AI ha passato al setaccio più di un milione di studi e ne ha segnalati 500, compreso questo. Errore o frode? Non si sa: chi l'ha fatta non giudica le intenzioni.
- **Media:** screenshot nostro del rapporto di Blacklight (10/12: «Hundreds of papers report randomly generated numbers as data»).

### 06 — Chiusura
- Profilo grande · **Titolo:** CONOSCI CHI FA *RICERCA*? · **Pulsante:** 📩 Mandalo a chi lavora nella ricerca · in fondo: 🔔 Seguici per non perdere le prossime notizie.

### Copertine alternative
- **b** (`exports/copertina-b.png`): UN'AI HA CONTROLLATO / UN MILIONE DI STUDI: / *500 SOSPETTI* (titolo a del menu) · screenshot del rapporto Blacklight
- **c** (`exports/copertina-c.png`): NUMERI TIRATI A SORTE: / CHI CONTROLLA / GLI *SCIENZIATI*? (titolo b del menu) · foto di Baker
- **d** (`exports/copertina-d.png`): titolo c · pagina dello studio su Nature + figura 2d (seconda idea di immagine del menu)
- **e** (`exports/copertina-e.png`): UN'AI HA LETTO / UN MILIONE DI STUDI. / C'È ANCHE *UN NOBEL* (titolo tweet proposto nel menu) · foto di Baker

### Hook alternativi
- «Un'AI ha letto un milione di studi e ha trovato numeri che sembrano tirati a sorte.»
- «Nemmeno un premio Nobel sfugge al controllo dell'AI.»
- «Chi controlla gli scienziati? Da oggi anche un'AI.»

### Caption (stile tweet · `caption_check.py --tipo notizia --stile tweet --parole "nobel,studi"`: ✅ CAPTION PRONTA, 793 caratteri, 5 hashtag)
> 🔬🤖 Un'AI ha controllato un milione di studi scientifici: 500 hanno numeri sospetti, anche uno del Nobel David Baker.
>
> L'ha fatto Blacklight. Il trucco: i programmi che "tirano a sorte" i numeri danno sempre la stessa sequenza. Se quella sequenza compare in uno studio come misura vera, qualcosa non torna.
>
> Baker ha chiesto scusa e il suo laboratorio ha rifatto le misure da capo. Su un'altra figura dello stesso studio il controllo è in corso.
>
> Attenzione: non è provato che sia una frode. Possono essere errori, come numeri di prova dimenticati. Ma sono passati sotto gli occhi di revisori e riviste.
>
> Tu cosa ne pensi? 🤔💬
>
> Fonti: New York Times, STAT, GeekWire, ANSA, Institute for Protein Design
>
> 📩 Mandalo a chi lavora nella ricerca
>
> #intelligenzaartificiale #ai #scienza #ricerca #nature

### Note sui contenuti e cautele
- **Mai «ha falsificato» né «frode» come fatto.** Blacklight stessa dice di non giudicare le intenzioni e cita spiegazioni innocenti (valori di prova lasciati in una figura, simulazioni non dichiarate). Detto nella slide 5 e in caption.
- **Non è lo studio del Nobel** (il Nobel 2024 è per il design delle proteine al computer): la frase sulla slide 4 è stata tolta dal proprietario il 17/12; la slide 2 dice «premio Nobel per la chimica nel 2024» e basta.
- «Quasi 450 numeri»: 150 valori per ciascuno dei 3 design della figura 2d coincidono con NumPy (seed 42), «salvo alcuni valori modificati» (CASRAI, OfficeChai). Per questo «quasi».
- «Lo firmano in 24»: 24 autori nella pagina di Nature (Baker è l'ultimo, autore corrispondente con Shunzhi Wang).
- «Dopo: rimisurato»: non è una correzione ufficiale di Nature, è la misura rifatta a mano dal laboratorio da 67 immagini al microscopio, pubblicata sul sito IPD il 14/12.
- La seconda figura (4g, fluorescenza) è ancora sotto controllo nel laboratorio di un collaboratore: detta solo in caption.
- Critiche (NYT): Blacklight ha spiegato poco del metodo e della revisione umana. Non sulle slide per spazio; si può aggiungere al posto di una frase della caption se il proprietario vuole.
- STAT (14/12): segnalati poi altri due articoli di Baker. Non usato (una fonte sola letta da qui).

### Fonti (solo in fondo alla caption)
- Vedi `fonti.md`.
