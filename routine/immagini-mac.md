# Immagini dal Mac con Draw Things (dal 15/12/2026)

Il Mac del proprietario (MacBook Air M5, 24 GB) genera immagini **in locale** con l'app Draw Things e il modello **FLUX.3 [klein] 5.6B (8-bit S)**, senza costi e senza servizi online. Le routine nel cloud non possono far girare Draw Things: chiedono le immagini su GitHub e il Mac le rimanda, come fa già il radar (`radar-mac.md`).

```
routine nel cloud                         GitHub (main)                      Mac del proprietario
strumenti/immagine.py chiedi  ──────►  immagini/richieste/<id>.json
                                        immagini/in-corso/<id>.json  ◄────  strumenti/mac/immagini-mac.sh
                                                                             (launchd, ogni minuto)
strumenti/immagine.py attendi ◄──────  immagini/uscite/<id>.jpg + .json ◄── Draw Things (draw-things-cli)
```

Un'immagine 768×1024 arriva di solito in **2–3 minuti** dalla richiesta (fino a un minuto di attesa del Mac, poi la generazione; la prima della giornata è più lenta perché il modello si carica).

## Quando si usano (regola 4 di `CLAUDE.md`)
- **Sì:** concetti astratti, consigli, scene ed esempi che non rappresentano niente di reale; gli **esempi veri dei prompt di immagini** nella rubrica `prompt` (il prompt si prova davvero, come dice la regola 3); copertine e slide dei post di prompt, guide e curiosità quando non c'è una foto vera da mostrare. Prendono il posto degli oggetti 3D di vetro e cromo quando servono una scena o un'atmosfera; gli oggetti 3D e le schede di interfaccia restano validi.
- **Mai:** per mostrare una persona, un prodotto, un'azienda o un fatto reali (lì ci vogliono foto e video veri); mai loghi o marchi veri; mai al posto della foto vera in una notizia; mai fotomontaggi di persone vere (per quelli valgono le regole dei fotomontaggi).
- **Reel:** si fanno sempre partendo da un video vero (`format/5-reel.md`). Un'immagine dal Mac in un Reel solo se il proprietario lo chiede.
- **Etichetta:** se un'immagine sembra una **foto vera**, nel messaggio al proprietario va scritto di attivare "Info sull'AI" su Instagram, e in `note.md` del post. Per le illustrazioni chiaramente disegnate non serve.
- In `fonti.md` del post: "Immagine creata da noi con FLUX.3 [klein] (Draw Things, in locale)". In caption non si scrive niente.

## Come si scrive il prompt
FLUX.3 [klein] è addestrato su **descrizioni complete della scena**: un prompt corto dà immagini generiche.
- **In inglese**, 40–90 parole, una sola scena: soggetto, ambiente, luce, inquadratura o obiettivo, stile, colori.
- **Niente scritte nell'immagine**: chiudi con `no text, no letters, no logos`. Titoli e testi li mettono le slide.
- **Colori del brand** per le immagini di concetto: fondi scuri o blu notte, luce e accenti blu elettrico (`#2340FF`), niente giallo. Per gli esempi dei prompt di immagini, il prompt è quello del post e i colori sono i suoi.
- **Oggetti concreti descritti bene**: forma, materiale, colore. Esempio: non "cornetto" (per il modello è il gelato) ma "a flaky golden crescent-shaped croissant".
- Niente nomi di persone reali, marchi, loghi, personaggi protetti.

Esempio (concetto "l'AI che legge i documenti per te"):
> A translucent glass robot hand gently turning the pages of a thick paper document on a dark navy desk, electric blue rim light from the left, soft reflections on the glass, shallow depth of field, editorial studio photography, minimal and clean, no text, no letters, no logos

## Il giro: genera → valuta → migliora (massimo 2 giri)
1. **Chiedi presto.** Nel modo `bozza`, chiedi le immagini appena sai cosa serve (`chiedi`), così il Mac lavora mentre scrivi i testi; poi `attendi`.
2. **Due varianti** per ogni immagine importante (`--varianti 2`), una per le altre.
3. **Guardale tutte** (Read sul JPG) e dai un voto da 1 a 5 su ognuno di questi punti:
   - fa vedere quello che serve alla slide (si capisce in un secondo, anche piccola nel riquadro);
   - niente difetti: mani e dita, oggetti fusi o doppi, scritte o lettere storte, facce strane;
   - nello stile del brand (colori, pulizia, niente giallo) e diversa dalle immagini dei post precedenti;
   - rispetta i limiti qui sopra (niente persone, prodotti o loghi reali).
4. **Decidi:** voto più basso **4 o 5** → si usa. **3** → un giro di correzione. **1–2** → nuovo prompt.
   - **Correzione** di un difetto o di un dettaglio: `--base immagini/uscite/<id>.jpg` e il prompt diventa un'istruzione che dice **solo cosa cambia** ed elenca **cosa resta fermo** (il modello tiene ferme le cose che nomini):
     `Replace the bread roll on the plate with a flaky golden crescent-shaped croissant. Keep the cup, the table, the chairs, the street, the lighting and the composition exactly the same.`
   - **Nuovo prompt** se è sbagliata la scena: più dettagli concreti, e un altro seme.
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

**Esiti:** `0` pronte · `3` il Mac ci sta ancora lavorando, rilancia `attendi` con gli stessi id · `2` **il Mac non risponde** (spento, addormentato, senza rete): vai avanti senza (oggetti 3D o schede) e scrivilo al proprietario nel messaggio della fermata · `1` errore, il motivo è scritto (per esempio Draw Things da sistemare sul Mac): stessa cosa, avanti senza e diglielo.

Le immagini non bloccano mai una routine: se il Mac non c'è, il post si fa lo stesso.

## Installazione sul Mac (una volta)
Nel Terminale (Cmd+Spazio, «Terminale»), una riga alla volta.
1. Draw Things dal Mac App Store, con **FLUX.3 [klein] 5.6B (8-bit S)** scaricato (fatto il 15/12/2026).
2. Il programma a riga di comando di Draw Things:
   ```
   brew install draw-things-cli
   ```
3. Aggiorna la copia del repository e installa la fabbrica:
   ```
   cd ~/Desktop/Claude/scopri__ai
   git pull
   bash strumenti/mac/installa-immagini.sh
   ```
   Controlla il programma e il modello, fa un'**immagine di prova** e te la apre, poi fa partire la fabbrica ogni minuto. Deve finire con «✅ Fabbrica di immagini installata».
4. Il Mac deve restare acceso e sveglio come per il radar (`radar-mac.md`, passi 4–6: permesso per la Scrivania a `/bin/bash`, accensione alle 6:55, corrente e coperchio aperto). Se il radar funziona, è già tutto a posto.

## Se qualcosa non va
- **Diario:** `~/Library/Logs/scopri-immagini.log` (si apre con `open ~/Library/Logs/scopri-immagini.log`). Scrive solo quando c'è da lavorare.
- **«modello non impostato» o «Draw Things non ha prodotto l'immagine»:** rilancia `bash strumenti/mac/installa-immagini.sh` e guarda cosa dice. Per usare un'altra versione del modello: `MODELLO=<nome del file> bash strumenti/mac/installa-immagini.sh` (i nomi con `draw-things-cli models list | grep -i klein`).
- **Lentezza:** mentre la fabbrica lavora, meglio non generare anche a mano nell'app Draw Things (due modelli insieme riempiono i 24 GB).
- **Richieste vecchie:** se il Mac resta spento più di 3 ore, al risveglio le richieste rimaste vengono scartate (finiscono in errore "scaduta"), così non lavora per niente.
- **Fermare la fabbrica:** `launchctl bootout gui/$(id -u)/it.scopriai.immagini`. Per riattivarla si rilancia `installa-immagini.sh`.
