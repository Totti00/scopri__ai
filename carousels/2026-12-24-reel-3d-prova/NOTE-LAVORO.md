# Note di lavoro: prova 3D «Riposa il pollice. Scorro io.» (24/12/2026)

Prima tre immagini ferme, poi una bozza in movimento con il suono (`prove/bozza.mp4`, 540×960, in ciclo; dalla terza versione dura 15,2 secondi). Il video a grandezza piena non è ancora stato calcolato: decide il proprietario.

- **Regia:** `REGIA-FILM.md`. **Tempi e pose:** `blender/tempi.json`. **Movimento:** `blender/film.py` (le pose già fatte si saltano, quindi si può interrompere e riprendere).
- **Suono:** `audio/suono.py`, legge gli stessi tempi.
- **Montare la bozza:** `film.py filma CARTELLA muta.mp4 foglio.jpg`, poi `ffmpeg -i muta.mp4 -i suono.wav -c:v copy -c:a aac -b:a 192k bozza.mp4`.
- **Dopo la prima bozza:** testa più su mentre gira (si vedono gli occhi), frigo chiuso con maniglia, calamite e cartolina del mare, giornale in testa inclinato verso di noi, cartello «Segui» che passa dietro al logo, piedi che dondolano nel finale.
- **Dopo la seconda bozza** (due revisori, uno come spettatore e uno sulla tecnica):
  - «Segui» resta fermo più a lungo (228 pose invece di 216), è più a sinistra (le scritte finiscono a x 948 su 1080, prima dei pulsanti di Instagram) e il robottino annuisce verso chi guarda;
  - secondo cartello «Le novità / sull'[AI].» al posto di «Le [novità].»: prima «AI» si leggeva solo dopo 11 secondi. **Testo nuovo, lo decide il proprietario.** Per tornare indietro: in `film.py`, cartello `B`, `riga('Le', 'novità')`;
  - «Le cose assurde» compare quando la manovella cede (posa 126), non prima; all'inizio si vede il frigo chiuso, così la spiaggia sorprende di più;
  - giornale: si chiude a tettuccio sul pomello e scivola via, prima bucava il coperchio; pallone: esce dal frigo aperto ed è più luminoso; capelli una posa dopo;
  - grana ferma (stesso seme in tutte le pose), così quello che sta fermo non sfarfalla.
  - `film.py controlla`: nessun oggetto compenetrato oltre 0,1 unità; il guanto resta sul manico a ogni angolo.
## Cosa c'è
- `prove/S1.jpg` (aggancio), `S2.jpg` (fatica), `S3.jpg` (finale), 1080×1920; `insieme.jpg` le mostra affiancate.
- `prove/robottino-immagine-e-3d.jpg`: il robottino delle foto accanto a una **prima** versione 3D (oggi testa, guanti e occhi sono diversi).
- `blender/robot.py` (pupazzo e pose), `scena.py` (palazzo, stanze, argano, pavimento), `foto.py` (pose delle tre immagini, luci, scritte, camera, colore), `contratto.json` (misure).
## Cosa è cambiato dopo la revisione
- S1: il cartello è più piccolo, si vede la stanza del tostapane intera e quasi metà della successiva; palazzo e catena sono mossi davvero, robottino e scritte nitidi.
- Argano girato di 42°, manico più lungo, guanti rifatti: ora si capisce che la mano stringe il manico.
- Testa: dopo una seconda correzione è di nuovo lana chiara e liscia, a fibre corte, come nella foto (i peli lunghi la facevano sembrare screpolata). Guanti grigio-rosati, con fibre. Luce delle stanze abbassata di circa un quinto.
- S2: una mano tira e l'altra è buttata indietro. Con due mani sul manico sembravano un rotolo unico.
- S3: sbuffo di ovatta a bioccoli staccati, cartello senza cornice bianca, «Segui» più grande.
- Nota del revisore non seguita: la riga di S3 in due righe. Con le maiuscole a 70 px sarebbe larga circa 1060 px su 1080: resta su tre.
## Come si rifà
    D=/tmp/claude-0/s/338458521755/scratchpad/tre-d
    flock $D/render.lock $D/venv/bin/python blender/foto.py S1 uscita.jpg --k 1 --s 96     # finale
    ... foto.py S1 uscita.jpg --k .5 --s 16                                                # bozza, circa 25 s
    ... foto.py sviluppa file.exr uscita.jpg                                               # solo il colore, senza render
Serve Python con `bpy` 5.2 e `numpy scipy pillow fonttools brotli skia-pathops contourpy`. Oggi sono nella cartella
temporanea `$D/foto/pylib`: se sparisce si reinstallano e si indica la cartella con la variabile `FOTO_TMP`.
## Tempi misurati (4 processori, niente scheda grafica)
| Qualità | Un'immagine | 15 s a due = 225 immagini |
|---|---|---|
| 1080×1920, 96 campioni | 7–9,8 min | 26–37 ore |
| 1080×1920, 56 campioni (le finali del 24/12) | 5,5–6,4 min | 21–24 ore |
| 1080×1920, 32 campioni | 3,5 min (S1) | circa 13 ore |
| 720×1280, 32 campioni, poi ingrandite | 1,6 min (S1) | circa 6 ore |

A 32 campioni a occhio è quasi uguale alla finale; a 720 si perde un po' di peluria. In più 6–12 s per immagine per montare la scena.
Misurato sul film (24/12): a 540×960 e 12 campioni circa 20 s a posa; a 1080×1920 e 16 campioni 98–125 s a posa, quindi circa 7 ore per le 228 pose.
## Cosa resta debole
- S1: la mano alzata dice «ciao» almeno quanto «fermo». Il gesto si chiarisce solo in movimento.
- Tostapane (S1) e porta del frigo (S2) sono quasi bianchi, con poco dettaglio.
- I riflessi dei due occhi non sono uguali: nel destro il quadratino è più piccolo e centrale.
- S2: il guanto sul manico si vede di taglio e il pollice è nascosto; il coperchio arriva a circa 8 px dal bordo sinistro.
- S3: è la più blu e la più affollata (nell'immagine ferma «Ogni giorno» arriva a x 1040; nel film è stato spostato). Il blu in luce è un po' più chiaro del #2340FF.
- In fondo (circa y 1885) resta una fascia d'ombra appena visibile, dove Instagram mette la didascalia.
