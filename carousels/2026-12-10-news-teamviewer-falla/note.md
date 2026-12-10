# Note — TeamViewer, falla da 10 su 10 (finale, 10/12/2026)

## Decisioni del proprietario (seconda fermata, 10/12/2026)
- Bozza approvata: stile tweet, 6 slide (copertina, 4 slide interne, chiusura), niente Reel.
- **Copertina b** al posto della a: «Una falla apriva / la porta *del tuo PC*», con l'avviso ACN (`media/acn-avviso.png`). In `tweet.json` c'è lo stesso spazio indivisibile di `tweet-b.json` tra «la» e «porta», quindi va a capo uguale. Le slide 2–6 non sono cambiate.
- **Hashtag** secondo la regola di sempre: `#teamviewer #sicurezzainformatica #cybersecurity #tecnologia #intelligenzaartificiale` (tolto #computer). Il resto della caption è quello della bozza, parola per parola.
- Nuovo testo alternativo per la slide 1 (avviso ACN e titolo b).

## File finali
- `exports/slide-01.png` … `slide-06.png`: PNG 1080×1350. Non ci sono video, quindi niente MP4 né `-completo`.
  - `slide-01.png` è identica, byte per byte, alla `copertina-b.png` della bozza.
  - Le slide 2–6 sono uguali a quelle approvate: git non le vede cambiate.
- `exports/contact-sheet.jpg`: rifatto, con la copertina b.
- `exports/copertina-b.png`, `copertina-c.png`, `copertina-d.png`: copertine alternative della bozza, non toccate (md5 controllato prima e dopo). Si pubblica `slide-01.png`, non queste.
- `pubblicazione/01-caption.txt` (788 caratteri) e `pubblicazione/02-testi-alternativi.txt` (6 testi, ognuno sotto «Slide N»). Niente commenti fissati: non servono.
- `publish.json`, `copy.md` (versione finale), `fonti.md` e questo file.
- Comandi usati: `python3 strumenti/tweet.py carousels/2026-12-10-news-teamviewer-falla/tweet.json` (senza `--anteprima`) e `python3 .claude/skills/scopri-carousel/scripts/publish-pack.py carousels/2026-12-10-news-teamviewer-falla`.
- La copertina a della bozza (titolo a con l'immagine dell'app) era `slide-01.png` della bozza. Il render finale l'ha sostituita con la b; la si ritrova nel commit della bozza (2551fb6).

## Dubbi rimasti
- **Testo alternativo della slide 1 di 148 caratteri**, oltre i 140 consigliati. `publish-pack.py` dà l'avviso «alt text 1 is 148 characters (aim ≤ 140)». È il testo chiesto dal proprietario e Instagram lo accetta senza problemi. Per stare sotto i 140 basta togliere «il titolo»: «…; sotto, «Una falla apriva la porta del tuo PC».» fa 138 caratteri.
- Nello stesso testo ho scritto «; sotto, il titolo …» al posto di «, sotto il titolo …». Nella slide il titolo sta sotto l'avviso, e con la virgola dopo «sotto» si capisce.
- **Il titolo b non nomina TeamViewer.** Il nome c'è nell'avviso ACN dell'immagine («Rilevata vulnerabilità in TeamViewer») e nella prima riga della caption. Chi non ha TeamViewer non corre rischi, e la slide 2 lo chiarisce subito («nel computer con TeamViewer»).
- **Accento non in grassetto nelle slide 2–5** («senza password», «chiusa», «mamma e papà», «disinstallalo»). Il colore è lilla, ma il peso resta quello normale del testo: in `strumenti/tweet.py` la regola `b.hl{font-weight:inherit}` vince su `.hl{font-weight:700}`. Il problema è già annotato dal 28/10 (Genie 4) e va ancora deciso. Era così anche nella bozza approvata, quindi non l'ho toccato. Nei titoli di copertina e chiusura non si nota, perché sono già in peso 900.
- **#intelligenzaartificiale** su una notizia senza AI: l'ha scelto il proprietario, secondo la regola di `brand/crescita.md`.
- Le testate a conferma (Tom's Hardware Italia, Malwarebytes, Help Net Security, Neowin, TurboLab) vengono dalla ricerca del mattino: oggi non le ho rilette. Le due fonti principali (TeamViewer e ACN) le ho ricontrollate alle 12:45 e non sono cambiate.
- La notizia è del 7/12, cioè di tre giorni fa: meglio uscire presto (vedi gli orari).

## Prompt
- Nessun prompt in questo post.

## Musica consigliata
Umore: news lampo, elettronica carica con un po' di tensione da «allarme informatico», ma senza panico: la falla è già chiusa. Solo strumentale.
Ho escluso tutti gli artisti già usati o consigliati (`brand/musica-usata.md` e note dei post precedenti): Daft Punk, Justice, M83, Henry Mancini, Lalo Schifrin, Moderat, Jon Hopkins, Ratatat, Chemical Brothers, Kavinsky, Gesaffelstein, Boards of Canada, Aphex Twin, Röyksopp, Mr. Oizo, Vitalic, Boys Noize, Trent Reznor & Atticus Ross, Carpenter Brut, Perturbator, Tangerine Dream, Nujabes, Idealism, Kupla, Tomppabeats, Jinsang, Saib, Bonobo, Floating Points e Tycho. Gli ultimi due post (Microduck del 24/10 e Genie 4 del 28/10) avevano l'audio originale, senza musica.
1. **Chromatics – Tick of the Clock** (strumentale, dalla colonna sonora di Drive): un ticchettio teso, va con «aggiornalo oggi».
2. **Stephan Bodzin – Powers of Ten** (strumentale, techno melodica che cresce): la più carica. Partire da dove entra il ritmo pieno.
3. **Kyle Dixon & Michael Stein – Stranger Things** (il tema della serie, strumentale): synth tesi, aria da porta lasciata aperta. È più calma e lascia leggere i bollettini.
Il proprietario controlla che ci siano nella libreria di Instagram. Se tra le canzoni di tendenza (↗) c'è una strumentale adatta, ha la precedenza. Il brano scelto va scritto in `brand/musica-usata.md`.

## Musica usata
Da scrivere quando il proprietario sceglie (anche in `brand/musica-usata.md`).

## Orari consigliati
- **Oggi, giovedì 10/12/2026, alle 18:00** (il mio consiglio): la caption dice «aggiornalo oggi» e la notizia ha già tre giorni.
- In alternativa **domani, venerdì 11/12, alle 12:30**: tre ore prima dei prompt del venerdì (15:30, `calendario.md`), quindi la distanza minima di 3 ore c'è.
- L'etichetta «Info sull'AI» non serve: niente fotomontaggi né immagini generate.

## Controllo finale (`brand/controllo-finale.md`)
- **Copertina:** 8 parole, titolo in 2 righe maiuscole (lo stile tweet ne ammette al massimo 3), accento lilla su «del tuo PC». C'è un elemento vero e grande: l'avviso ACN occupa i primi 900 px. In fondo c'è «SCORRI PER SAPERNE DI PIÙ →», nella posizione dello stile tweet. Non spiega già tutto: dice che c'era una falla, non quale né cosa fare.
- **Miniatura:** a 360 px e nel ritaglio 3:4 della griglia il titolo si legge tutto ed è lontano dai bordi.
- **Seconda slide:** collegata alla copertina («una falla» → «Una falla da 10 su 10» e cosa permetteva) e sta in piedi da sola.
- **Il meglio all'inizio:** gravità e conseguenze nella slide 2, cosa fare nella 4.
- **Prova dei titoli:** «Una falla apriva la porta del tuo PC» → «Una falla da 10 su 10» → «Nessun attacco noto» → «Aggiornalo alla 15.84.7» → «Non puoi aggiornare subito?» → «Chi ti chiama quando il PC non va?». La storia fila.
- **Testo:** slide interne tra 26 e 33 parole, al massimo 4 righe (lo controlla `tweet.py`), una cosa per slide. Nessuna parola da sola in fondo a una riga.
- **Slide pulite:** niente contatore, niente «NEWS LAMPO», niente fonti né autori. Niente scritte sotto le immagini, immagini intere e a colori, formato 1080×1350.
- **Invito:** uno solo, «📩 Mandalo a chi ti chiede aiuto col PC», uguale nella chiusura e in caption. La riga 🔔 Seguici sta solo sull'ultima slide.
- **Caption:** 788 caratteri (sotto gli 800), prima riga di 114, 5 hashtag in fondo, «Tu cosa ne pensi? 🤔💬», «Fonti: …» prima dell'invito e degli hashtag. Risultato: CAPTION PRONTA.
- **Regola 5:** niente «hackerato», e nessun attacco attribuito a TeamViewer. Tutto al passato («apriva», «poteva»), con «Non risultano attacchi».
- **Regola 1 e regola 6:** due fonti di livello 1 (TeamViewer e ACN). Argomento mai trattato: nel menu è stato cercato «teamviewer» in `archivio/`, `carousels/` e `notizie/`.
- **Niente slide «In breve»:** nello stile tweet il carosello finisce con la chiusura, come approvato in bozza, e con 4 slide interne non serve.
- **Lista del §8 di `build-guide.md`** (per quanto vale nello stile tweet): niente parole sole sull'ultima riga, niente oggetti sopra il testo, un solo accento per slide, copertina leggibile in miniatura.
