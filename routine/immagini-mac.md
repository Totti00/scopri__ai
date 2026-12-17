# Immagini dal Mac con Draw Things (dal 15/12/2026)

Il Mac del proprietario (MacBook Air M5, 24 GB) genera immagini **in locale** con l'app Draw Things e il modello **FLUX.3 [klein] 5.6B (8-bit S)**, senza costi e senza servizi online. Le routine nel cloud non possono far girare Draw Things: chiedono le immagini su GitHub e il Mac le rimanda, come fa già il radar (`radar-mac.md`).

**Le immagini le fa l'app Draw Things**, tramite il suo server interno (API Server, gRPC, porta 7859): il programma a riga di comando `draw-things-cli` fa solo da tramite. Da solo, il programma di Homebrew (26.1128.0) sull'M5 con i modelli 8-bit S produceva solo rumore colorato, mentre l'app genera bene (provato il 15/12/2026). **L'app deve restare aperta (anche in background) con il server acceso**: Draw Things non riaccende il server da solo quando l'app si riapre, quindi dopo ogni riavvio dell'app o del Mac va riacceso a mano. Se è spento, la routine se ne accorge in pochi secondi e lo scrive al proprietario.

```
routine nel cloud                         GitHub (main)                      Mac del proprietario
strumenti/immagine.py chiedi  ──────►  immagini/richieste/<id>.json
                                        immagini/in-corso/<id>.json  ◄────  strumenti/mac/immagini-mac.sh
                                                                             (launchd, ogni minuto)
strumenti/immagine.py attendi ◄──────  immagini/uscite/<id>.jpg + .json ◄── app Draw Things (via draw-things-cli --remote)
```

Un'immagine 768×1024 arriva di solito in **2–3 minuti** dalla richiesta (fino a un minuto di attesa del Mac, poi la generazione; la prima della giornata è più lenta perché il modello si carica).

## Quando si usano (regola 4 di `CLAUDE.md`)
- **Sì:** concetti astratti, consigli, scene ed esempi che non rappresentano niente di reale; gli **esempi veri dei prompt di immagini** nella rubrica `prompt` (il prompt si prova davvero, come dice la regola 3); copertine e slide dei post di prompt, guide e curiosità quando non c'è una foto vera da mostrare. Prendono il posto degli oggetti 3D di vetro e cromo quando servono una scena o un'atmosfera; gli oggetti 3D e le schede di interfaccia restano validi.
- **Loghi e marchi veri: sì** (deciso dal proprietario il 16/12/2026): un'immagine di concetto può avere il logo o il nome di un'azienda o di un prodotto (es. il logo di OpenAI, la scritta «GPT-6.3 Astra»). Il nome si scrive tra virgolette nel prompt, con posizione, carattere e materiale; il logo si descrive com'è fatto (FLUX lo disegna spesso male: si controlla e, se è storto, si rifà o si mette il logo vero sopra con il codice).
- **Mai:** il volto di persone reali; per mostrare una persona o un fatto reali (lì ci vogliono foto e video veri); mai al posto della foto vera in una notizia; mai fotomontaggi di persone vere (per quelli valgono le regole dei fotomontaggi).
- **Reel:** si fanno sempre partendo da un video vero (`format/5-reel.md`). Un'immagine dal Mac in un Reel solo se il proprietario lo chiede.
- **Etichetta:** se un'immagine sembra una **foto vera**, nel messaggio al proprietario va scritto di attivare "Info sull'AI" su Instagram, e in `note.md` del post. Per le illustrazioni chiaramente disegnate non serve.
- In `fonti.md` del post: "Immagine creata da noi con FLUX.3 [klein] (Draw Things, in locale)". In caption non si scrive niente.

## Come si scrive il prompt (regole ufficiali di Black Forest Labs, verificate il 15/12/2026)
Draw Things non allunga i prompt da solo: quello che scrivi è tutto quello che il modello sa. Il programma ufficiale con cui BFL riscrive i prompt per FLUX.3 [klein] produce **un paragrafo in prosa di 100–350 parole**: si scrive così, come una didascalia completa dell'immagine finita. Lo strumento rifiuta i prompt troppo corti, in italiano o con frasi in negativo.

**Forma:** in **inglese**, **100–250 parole**, **un solo paragrafo** di frasi complete (non un elenco di parole chiave), una sola scena.

**Ordine** (quello del riscrittore ufficiale):
1. **Mezzo e stile, come prima parola:** `Studio photograph`, `Editorial photograph`, `Product photograph`, `3D render`, `Isometric illustration`, `Flat vector illustration`…
2. **Inquadratura e obiettivo:** `shot on a 50mm lens at eye level, vertical composition`. Sfocatura e bokeh solo se servono davvero.
3. **Soggetto principale** con la sua **posizione nel fotogramma** (`in the center`, `in the lower third`, `on the left side`) e i dettagli che si possono indicare col dito: forma, materiale, colore, superficie, quantità esatte (`three glass cubes`, non `some cubes`).
4. **Elementi secondari**, ognuno con la sua posizione e il rapporto con gli altri (chi tiene cosa, cosa sta dietro a cosa).
5. **Luce:** da dove arriva, di che colore, che ombre fa (`a narrow cool white key light from the upper left, long soft shadows toward the right`).
6. **Colori** in parole. Per le immagini di concetto, quelli del brand: `deep navy`, `near-black`, `electric cobalt blue (#2340FF)`; niente giallo né oro.
7. **Uno o due dettagli normali e imperfetti** (solo per l'aspetto da foto): un po' di polvere, una piega nella carta, un graffio sul metallo, una goccia di caffè. Rendono l'immagine credibile.
8. **Sfondo**, breve: circa un sesto del testo.

**Regole:**
- **Solo cose che si vedono.** Niente lodi (`beautiful`, `stunning`, `masterpiece`, `8k`, `best quality`, `award-winning`), niente emozioni (`a feeling of hope`), niente frase finale sull'atmosfera.
- **Mai frasi in negativo** (`no text`, `without people`, `no logos`): FLUX non ha il prompt negativo e una negazione può richiamare proprio la cosa da evitare. **Si descrive cosa c'è:** `blank unmarked pages`, `an empty street`, `a smooth plain wall`, `a matte cover with a clean surface`.
- **Scritte:** di solito nessuna (le mettono le slide), quindi superfici vuote descritte come tali. Se una scritta serve davvero (per esempio un prompt del post che la chiede), il testo esatto va **tra virgolette**, con carattere, grandezza e posizione.
- **Persone:** solo inventate, mai reali. Per ognuna in primo piano: età indicativa, aspetto, capelli, vestiti, posa.
- Marchi e loghi ammessi (16/12/2026); niente celebrità né volti di persone reali, niente personaggi protetti.
- **Composizione pensata per il formato** (di solito verticale 3:4): di' dove sta ogni cosa, così il modello non sceglie da solo il taglio.
- Oggetti nominati in modo che non si possano fraintendere: non `cornetto` (per il modello è il gelato) ma `a flaky golden crescent-shaped croissant`.
- Ogni prompt si salva in `carousels/<slug>/prompt-immagini/<nome>.txt` e si passa con `--prompt-file`: così si può rifare uguale e il proprietario lo vede se lo chiede.

**Esempio 1: concetto** ("l'AI che legge i documenti per te", formato verticale)
> Studio photograph in a clean editorial style, shot on a 50mm lens at eye level, vertical composition. A dark navy desk fills the lower third of the frame, its matte surface catching faint reflections. In the center, a sculpted hand made of translucent glass rests on a thick stack of cream-colored paper documents, its index finger lifting the corner of the top page as if turning it. The glass is perfectly clear, with thin cobalt blue refractions along the knuckles and fingertips. The pages are blank and unmarked, slightly curled at the edges, and one sheet near the bottom sticks out at a soft angle. A narrow strip of cool white key light falls from the upper left, while an electric cobalt blue rim light (#2340FF) outlines the hand and the paper edges from behind on the right. A thin film of dust is visible on the desk next to the stack, and a small steel paper clip lies near the bottom right corner. The background is a smooth gradient from deep navy to near black, empty and softly out of focus.

**Esempio 2: risultato di un prompt della rubrica `prompt`** (foto di cibo per un bar)
> Editorial food photograph taken in natural window light, shot on an 85mm lens from a 45-degree angle, vertical composition. A round white marble café table occupies the lower half of the frame. On its left side sits a white porcelain cup of cappuccino on a matching saucer, the milk foam shaped into a small heart, a silver teaspoon resting on the right edge of the saucer and a thin coffee drip running down the side of the cup. To the right of the cup, on a small white plate, lies a flaky golden crescent-shaped croissant lightly dusted with powdered sugar, with a few crumbs scattered on the marble beside it. Warm late-afternoon sunlight enters from the left and casts long soft shadows of the cup and the croissant toward the right edge of the frame. Behind the table, softly blurred, a cobblestone street in Rome with ochre and terracotta facades, a green wooden shutter half open and two empty wicker chairs. The palette is warm and natural: honey tones on the pastry, creamy whites, cool grey stones.

**Le modifiche** (con `--base`): 30–150 parole, in inglese.
- **Una sola modifica per giro**, in forma di ordine (`Replace…`, `Remove…`, `Change…`).
- Descrivi **lo stato finale concreto** e le conseguenze: ombre, riflessi, luce.
- Per togliere qualcosa, di' **cosa riempie lo spazio**.
- **Chiudi elencando cosa resta uguale** (il modello tiene ferme solo le cose che nomini).
- Se cambia **tutta la scena** (notte, inverno, un'altra luce), non dare un ordine di una riga: scrivi la descrizione completa del risultato, come un prompt nuovo, e chiudi con `Keep the framing and composition exactly the same.`

> Replace the bread roll on the small white plate with a flaky golden crescent-shaped croissant lightly dusted with powdered sugar, lying in the same position and casting a matching soft shadow toward the right. Keep the cappuccino cup, the spoon, the marble table, the chairs, the street, the warm light from the left and the framing exactly the same.

> Remove the parked white car in the background and continue the cobblestone street and the ochre building facade where it stood, with the same soft blur. Keep everything else in the image exactly the same.

**Controllo prima di mandare** (lo strumento controlla i primi quattro punti):
1. Almeno 100 parole (30 per una modifica)?
2. In inglese?
3. Niente frasi in negativo e niente lodi?
4. Una modifica chiude dicendo cosa resta uguale?
5. Comincia con il mezzo e lo stile? Ogni cosa ha la sua posizione? La luce ha una direzione? Materiali e colori sono detti? C'è un dettaglio imperfetto (per le foto)?

Eccezione: nella rubrica `prompt`, per mostrare cosa produce **il prompt pubblicato così com'è**, si manda quel prompt con `--prompt-del-post` (lo strumento non controlla la lunghezza).

## Il giro: genera → valuta → migliora (massimo 2 giri)
1. **Chiedi presto.** Nel modo `bozza`, chiedi le immagini appena sai cosa serve (`chiedi`), così il Mac lavora mentre scrivi i testi; poi `attendi`.
2. **Due varianti** per ogni immagine importante (`--varianti 2`), una per le altre.
3. **Guardale tutte** (Read sul JPG), con il prompt accanto, e dai un voto da 1 a 5 su ognuno di questi punti:
   - fa vedere quello che serve alla slide (si capisce in un secondo, anche piccola nel riquadro);
   - niente difetti: mani e dita, oggetti fusi o doppi, scritte o lettere storte, facce strane;
   - nello stile del brand (colori, pulizia, niente giallo) e diversa dalle immagini dei post precedenti;
   - rispetta i limiti qui sopra (niente volti di persone reali; loghi ammessi e disegnati bene).
4. **Decidi:** voto più basso **4 o 5** → si usa. **3** → un giro di correzione. **1–2** → nuovo prompt.
   - **Correzione** di un difetto o di un dettaglio: `--base immagini/uscite/<id>.jpg` e un'istruzione di modifica scritta come dice "Le modifiche" qui sopra (una sola cosa per giro, chiusa da cosa resta uguale).
   - **Nuovo prompt** se è sbagliata la scena: riscrivilo partendo da quello che non andava (più dettagli concreti sul punto sbagliato, posizioni più precise), e un altro seme.
5. Dopo **2 giri** senza un 4, lascia perdere: oggetti 3D o schede di interfaccia, e scrivilo nelle note.
6. Copia l'immagine scelta in `carousels/<slug>/media/` (con `--cartella` ci arriva già) e scrivi in `note.md` il prompt e il seme (sono nel JSON accanto al JPG): servono per rifarla uguale.

## Comandi
Dalla cartella del repository (`/home/user/scopri__ai`):
```
# prompt in un file, due varianti verticali, scaricate nella cartella del post
python3 strumenti/immagine.py genera --nome <slug>-copertina --prompt-file /tmp/prompt.txt \
        --varianti 2 --cartella carousels/<slug>/media

# chiedere subito e aspettare dopo
python3 strumenti/immagine.py chiedi --nome <slug>-slide3 --prompt-file /tmp/p3.txt   # stampa le righe "ID …"
python3 strumenti/immagine.py attendi <id> [<id> …] --cartella carousels/<slug>/media

# correggere un'immagine già fatta
python3 strumenti/immagine.py genera --nome <slug>-copertina-v2 --base immagini/uscite/<id>.jpg \
        --prompt "Change only … Keep everything else exactly the same." --cartella carousels/<slug>/media

python3 strumenti/immagine.py stato      # cosa c'è in coda e in lavorazione
```
Formati (`--formato`): `verticale` 768×1024 (3:4, il solito per i riquadri delle slide), `post` 1024×1280 (4:5), `quadrato` 1024×1024, `orizzontale` 1024×768, `storia` 768×1344.
**Con `--base` non mettere il formato**: l'immagine nuova tiene le misure di quella di partenza (al massimo 1280 px per lato). Se le proporzioni fossero diverse, Draw Things userebbe la foto solo come ispirazione invece di modificarla.

**Esiti:** `0` pronte · `3` il Mac ci sta ancora lavorando, rilancia `attendi` con gli stessi id · `2` **il Mac non risponde** (spento, addormentato, senza rete): vai avanti senza (oggetti 3D o schede) e scrivilo al proprietario nel messaggio della fermata · `1` errore, il motivo è scritto (per esempio Draw Things da sistemare sul Mac): stessa cosa, avanti senza e diglielo.

Le immagini non bloccano mai una routine: se il Mac non c'è, il post si fa lo stesso.

## Installazione sul Mac (una volta)
Nel Terminale (Cmd+Spazio, «Terminale»), una riga alla volta.
1. Draw Things dal Mac App Store, con **FLUX.3 [klein] 5.6B (8-bit S)** scaricato (fatto il 15/12/2026).
2. Nell'app Draw Things: impostazioni → scheda **All** → **API Server** → accendi **Enable** con il protocollo **gRPC** (porta 7859). Lasciala aperta in background. **Dopo ogni riavvio dell'app o del Mac il server va riacceso a mano** (Draw Things non lo ricorda: provato il 15/12/2026).
3. Il programma a riga di comando di Draw Things (fa da tramite verso l'app):
   ```
   brew install draw-things-cli
   ```
4. Aggiorna la copia del repository e installa la fabbrica:
   ```
   cd ~/Desktop/Claude/scopri__ai
   git pull
   bash strumenti/mac/installa-immagini.sh
   ```
   Controlla il programma, il modello e il server dell'app, fa un'**immagine di prova** e te la apre, poi fa partire la fabbrica ogni minuto. Deve finire con «✅ Fabbrica di immagini installata».
   **Dopo, si aggiorna da sola:** a ogni giro guarda se su GitHub c'è una versione nuova di `immagini-mac.sh` e usa quella, quindi non serve più il `git pull` a mano per la fabbrica.
5. Il Mac deve restare acceso e sveglio come per il radar (`radar-mac.md`, passi 4–6: permesso per la Scrivania a `/bin/bash`, accensione alle 6:55, corrente e coperchio aperto). Se il radar funziona, è già tutto a posto.

## Impostazioni di generazione
Stanno in `strumenti/mac/impostazioni-immagini.json`: 16 passi, CFG 1, campionatore DDIM Trailing (`"sampler": 16`), shift 16, le stesse dell'app Draw Things per FLUX.3 [klein] distillato. **Servono:** il programma da riga di comando non trova questo modello nel catalogo delle impostazioni consigliate e, senza il file, genera solo rumore colorato (provato il 15/12/2026). Si cambiano lì, su GitHub: il Mac le legge ogni volta dall'ultima versione.

## Disinstallare tutto
Nel Terminale:
```
cd ~/Desktop/Claude/scopri__ai
git pull
bash strumenti/mac/disinstalla-immagini.sh
```
Toglie il servizio che parte ogni minuto, la configurazione, il diario, il programma `draw-things-cli` con i suoi cataloghi, e salva su GitHub il file `immagini/SPENTA`: da lì in poi `strumenti/immagine.py` esce subito con esito 2 e le routine non chiedono più immagini al Mac. Alla fine chiede se spostare nel Cestino anche i dati dell'app Draw Things (i modelli, circa 10 GB).
L'**app Draw Things** si toglie a parte: con **AppCleaner** (toglie anche i suoi dati) oppure trascinandola nel Cestino. Trascinarla soltanto lascia i modelli in `~/Library/Containers/com.liuliu.draw-things`.
Non vengono toccati il radar, Homebrew, il repository e le immagini salvate a mano in `imm_generate_local`. Le regole su GitHub (`CLAUDE.md`, `costruttore-post`) restano: con `immagini/SPENTA` non fanno danni, e se la fabbrica non torna si possono togliere.
Per **reinstallare**: `bash strumenti/mac/installa-immagini.sh`, che toglie da solo `immagini/SPENTA`.

## Se qualcosa non va
- **Diario:** `~/Library/Logs/scopri-immagini.log` (si apre con `open ~/Library/Logs/scopri-immagini.log`). Scrive solo quando c'è da lavorare.
- **«l'app Draw Things è chiusa» o «il suo server è spento»:** apri l'app e accendi API Server con il protocollo gRPC (installazione, passo 2). Succede dopo ogni riavvio dell'app o del Mac.
- **Immagine fatta solo di rumore colorato:** la fabbrica non sta usando l'app (succede con `MOTORE=programma` nel file `~/.config/scopri-immagini.conf`) oppure mancano le impostazioni di `strumenti/mac/impostazioni-immagini.json`. Per capire, chiedi un'immagine con `--diagnosi`: nel JSON accanto al JPG ci sono il comando usato, il motore e il diario di Draw Things.
- **«modello non impostato» o «Draw Things non ha prodotto l'immagine»:** rilancia `bash strumenti/mac/installa-immagini.sh` e guarda cosa dice. Per usare un'altra versione del modello: `MODELLO=<nome del file> bash strumenti/mac/installa-immagini.sh` (i nomi con `draw-things-cli models list | grep -i klein`).
- **Lentezza:** la fabbrica usa l'app, quindi se nello stesso momento generi a mano nell'app i lavori si mettono in fila.
- **Richieste vecchie:** se il Mac resta spento più di 3 ore, al risveglio le richieste rimaste vengono scartate (finiscono in errore "scaduta"), così non lavora per niente.
- **Fermare la fabbrica:** `launchctl bootout gui/$(id -u)/it.scopriai.immagini`. Per riattivarla si rilancia `installa-immagini.sh`.
