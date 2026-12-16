# Note — Reel GPT-6.3 Astra e la roulette (finale, 16/12/2026)

Solo Reel in stile tweet, niente carosello. Viene dal radar delle 19:07 (`notizie/2026-12-16.md`, prima allerta). Il proprietario ha detto «vai» e voleva un titolo più d'effetto ("frega il casinò"). La bozza è saltata per arrivare primi (`routine/radar-virali.md`, punto 4).

## Versione pubblicata: titolo c (16/12/2026, scelta del proprietario: «Voglio il video con il titolo c»)
- `tweet.json` (prima era `tweet-c.json`): «GPT-6.3 Astra ==«indovina» la roulette== 4 secondi prima che la pallina si fermi. Può davvero *fregare il casinò*?» Video intero, 13,5 s, muto. Copertina a 5,7 s ("WILL LAND ON 34 RED").
- Il titolo "a" («Il video AI del giorno… C'è solo un piccolo problema») ora è in `tweet-a.json`, con l'anteprima `reel-tweet-a-anteprima.png`. La "b" resta in `tweet-b.json`.
- Caption riscritta per rispondere alla domanda del titolo («Può fregare il casinò? No: …»). ✅ CAPTION PRONTA · reel · notizia — 433/2200 caratteri · 4 hashtag · invito: 📩 Mandalo a … · domanda: sì · fonti: sì

## Versione finale (16/12/2026, dopo la risposta del proprietario)
Il proprietario: «"Questo video dice che" non mi piace per niente! Sii più intelligente, su Instagram c'è la gente adulta, non i bambini. Mi piace il formato reel completo, non tagliato».
- **Testo (`tweet.json`, 3 righe):** «Il video AI del giorno: GPT-6.3 Astra ==azzecca la roulette== 4 secondi prima. C'è solo *un piccolo problema*.» La cornice del video («Il video AI del giorno») c'è ancora, ma detta in modo naturale. Il "piccolo problema" lo spiega la caption: rien ne va plus, puntate già chiuse, e lo ammette anche l'autore (pasqualepillitteri.it, vedi `fonti.md`).
- **Video intero, non tagliato:** da 0 s a 13,5 s (`reel.mp4`, 1080×1920, muto). Non c'è più `reel-completo.mp4`, perché coincide con il Reel. Copertina a 5,7 s, su "WILL LAND ON 34 RED".
- **Alternative, solo come anteprima:**
  - `tweet-b.json` → `reel-tweet-b-anteprima.png`: «Nel video del giorno GPT-6.3 Astra azzecca il ==34 rosso== 4 secondi prima. Peccato che il croupier abbia già detto *«rien ne va plus»*.»
  - `tweet-c.json` → `reel-tweet-c-anteprima.png`: «GPT-6.3 Astra ==«indovina» la roulette== 4 secondi prima che la pallina si fermi. Può davvero *fregare il casinò*?»
  - Per usarne una: `python3 strumenti/tweet.py carousels/2026-12-16-news-astra-roulette/tweet-b.json` (o `tweet-c.json`). Sovrascrive `reel.mp4` e la copertina.
- **Caption:** riscritta per rispondere al "piccolo problema". ✅ CAPTION PRONTA · reel · notizia — 448/2200 caratteri · 4 hashtag · invito: 📩 Mandalo a … · domanda: sì · fonti: sì

_Tutto quello che segue è la prima versione, sostituita: testo «Questo video dice che…» e video tagliato da 3,2 s._

## Il Reel (`tweet.json`)
- Testo (3 righe): «Questo video dice che GPT-6.3 Astra ==indovina la roulette== 4 secondi prima. Può davvero *fregare il casinò*?»
  - La proposta del proprietario («GPT-6.3 Astra frega il casinò. Può battere sempre il banco») era falsa: lo dicono la regola 5 e la nota della comunità su X. Il gancio resta, ma come domanda e attribuito al video.
- Video: da 3,2 s per 10,3 s, cioè fino alla fine. `reel.mp4` dura 10,3 s (1080×1920, 30 fps, **senza audio**); il video intero (13,5 s) è in `reel-completo.mp4`.
- Scaletta del Reel:
  - 0 s (3,2 s dell'originale): la pallina appena lanciata e il riquadro "ASTRA IS CALCULATING… 8%";
  - 1,27 s: flash bianco sulla metà sinistra (è il cambio d'inquadratura dell'originale: 1 fotogramma bianco più 4 di dissolvenza);
  - verso 1,7 s: "WILL LAND ON 34 RED · locked 4.0 s before the drop";
  - verso 5,8 s: la pallina scende;
  - 7,3 s: secondo flash, più leggero, e primo piano della ruota;
  - 8,0 s: la pallina è ferma sul 34 e la grafica dice "LANDED ON 34 RED ✓ prediction correct", fino alla fine (2,3 s).
- Il primo fotogramma è già vivo: a sinistra il tavolo vero, a destra il calcolo in corso. I primi 3 s dell'originale ("WAITING FOR LAUNCH", il croupier gira la ruota) sono tolti.
- Finestra 16:9 piena (`adatta` cover, zoom 1, posizione 0,5). Il video 1920×790 è più largo del 16:9, quindi si perde circa il 13% per lato. Restano la ruota vera e il riquadro "34 RED". Si perdono le etichette piccole ai bordi (all'inizio se ne vede un pezzetto, "…ring" in basso a sinistra) e il bordo destro della ruota disegnata, dove alla fine la pallina verde è tagliata a metà.
  - Provata anche `"adatta": "contain"`: si vede tutto, ma il video scende da 608 a 444 px di altezza. Con `contain` e zoom 1.2 le etichette restano tagliate a metà, che è peggio.
- Sotto il video c'è «🔔 Segui Scopri AI» con «Ogni giorno l'AI che funziona davvero» (lo mette `tweet.py`).
- Copertina `reel-copertina.jpg`: 2,5 s del Reel (5,7 s dell'originale), con "WILL LAND ON 34 RED" e la ruota vera da vicino.

## Alternativa (solo anteprima)
- `tweet-b.json` → `reel-tweet-b-anteprima.png`: «In un video GPT-6.3 Astra ==indovina la roulette== 4 secondi prima. Può davvero *battere il banco*?» (3 righe). Qui l'evidenziato va a capo («indovina la / roulette»): si legge, ma è meno pulito della A.
- Se il proprietario sceglie la B: `python3 strumenti/tweet.py carousels/2026-12-16-news-astra-roulette/tweet-b.json` (circa 20 s). **Attenzione**: sovrascrive `reel.mp4`, `reel-completo.mp4` e `reel-copertina.jpg` della A.
- `reel-tweet-anteprima.png` è l'anteprima della A (quella finale), per confrontarle.

## Caption (`caption-reel.txt`)
- ✅ CAPTION PRONTA · reel · notizia — 448/2200 caratteri · 4 hashtag · invito: 📩 Mandalo a … · domanda: sì · fonti: sì
- Risponde alla domanda del titolo: no. È un solo giro, mai verificato, e la grafica non è di ChatGPT. L'AI può misurare quanto corrono pallina e ruota, ma le puntate si chiudono mentre girano ancora e al tavolo i dispositivi sono vietati.
- Per stare sotto i 450 caratteri (oltre, il controllo dei Reel avvisa): «Fonti: X, …» senza "(nota della comunità)", 4 hashtag invece di 5, invito corto «📩 Mandalo a chi ha un sistema per la roulette». La curiosità di Thorp e Shannon non ci stava: è qui sotto come commento.

## Commento da fissare (facoltativo)
«🎰 Lo sapevi? Già nel 1961 il matematico Edward Thorp e Claude Shannon, il padre della teoria dell'informazione, costruirono un computer nascosto in una scarpa per prevedere la roulette. È considerato il primo computer da indossare. Non indovinava il numero: indicava solo un ottavo della ruota su cui puntare. (Fonte: Wikipedia)»
Verificata su Wikipedia (voci «Wearable computer» ed «Edward O. Thorp», vedi `fonti.md`).

## Musica
Il video non ha audio (è muta anche la sorgente su X), quindi la musica strumentale la mette il proprietario su Instagram. Nessuno di questi brani è stato mai proposto né usato (controllati `brand/musica-usata.md` e le note dei post):
- David Holmes – «69 Police» (colonna sonora di Ocean's Eleven, il film del colpo al casinò): ritmo e tensione.
- Monty Norman – «James Bond Theme»: Bond al tavolo da gioco, la chitarra tesa accompagna l'attesa della pallina.
- Jean-Michel Jarre – «Oxygène, Pt. 4»: elettronica, se si vuole restare sul tech.
Si prende il pezzo più carico: il Reel dura 10,3 s. Il proprietario controlla che i brani ci siano nella libreria di Instagram e scrive in `brand/musica-usata.md` quello scelto.

## Orario
**Stasera 16/12, appena pronto, entro le 21:00**: il post originale sta ancora salendo (circa 255 mila visualizzazioni all'ora) e @barkmeta lo sta rilanciando; i concorrenti di solito arrivano il giorno dopo. Il Reel di Lyria 4 era previsto alle 20:00: se è già uscito, meglio lasciare almeno 30–45 minuti tra i due.

## Dubbi
- **Nessuna testata di livello 1 o 2** (vedi `fonti.md`): si racconta solo ciò che mostra il video, attribuito («Questo video dice che…»), con i suoi limiti. Seconda fonte: pasqualepillitteri.it.
- pasqualepillitteri.it nota che al taglio dei 4,5 s le velocità scritte sullo schermo saltano: potrebbero essere due spezzoni uniti. C'è anche un secondo taglio, verso i 10,5 s dell'originale (il passaggio al primo piano della pallina ferma). Non lo diciamo in caption perché non è provato, ma è una buona risposta se qualcuno chiede nei commenti.
- Non sappiamo se la ripresa del tavolo sia tutta vera. Non lo diciamo e non diciamo il contrario.
- Il riquadro del video dice "locked 4.0 s before the drop" (il radar riportava 4,1): il testo dice "4 secondi", giusto.
- «I dispositivi sono vietati» vale per i casinò: in Nevada è reato dal 1985 (nota della comunità: "devices/filming are banned (often felonies)"). Le regole cambiano da paese a paese.
- Niente "Info sull'AI": non abbiamo creato immagini o video con l'AI.
