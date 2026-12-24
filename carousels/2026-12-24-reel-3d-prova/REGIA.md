# Prova 3D: «Riposa il pollice. Scorro io.» (24/12/2026)

Prova di un Reel fatto tutto in 3D con Blender, seguendo il METODO di una guida trovata su X dal proprietario
(ruoli separati, prima le immagini ferme, numeri al posto degli aggettivi, un critico che non ha costruito niente).
In questa fase si fanno **solo immagini ferme**. Il video si anima solo se il proprietario dice di sì.

## L'idea (una frase)
Un robottino minuscolo gira una manovella e fa scorrere al posto tuo un palazzo infinito di cose fatte con l'AI:
è il gesto di Instagram (lo scorrimento) fatto da qualcuno che fatica per te. È anche il motivo per seguire la pagina:
«le novità sull'AI te le trovo io».

## Formato
Verticale 1080×1920. Il film finito durerebbe 14–15 s, in ciclo, animato "a due" come la stop-motion (15 pose al secondo).
Zone sicure di Instagram: i testi stanno fra y 230 e y 1440; sotto y 1000 niente di importante a destra di x 900; sotto y 1540 solo pavimento.

## Il protagonista
È LO STESSO robottino del Reel «Fin dove arriva l'AI?». Riferimento (guardarlo bene, ingrandito):
`carousels/2026-12-23-reel-motion-scopri/media/originali/A0-robottino.webp` e, senza coperchio e con i capelli, `A6-robottino-capelli.jpg`.
- corpo: scatola di legno arrotondata, un po' più stretta in basso, vernice blu #2340FF consumata sugli spigoli, dove si vede il legno; oblò di zinco con 8 rivetti sulla pancia
- testa: blocco arrotondato color crema (argilla/lana compatta), due occhi neri lucidi a bottone, sorriso ricamato con filo nero
- in testa, storto, un coperchio di pentola di smalto bianco con pomello, bordo scheggiato (è il coperchio del logo)
- braccia e gambe: molle nere; guanti di feltro bianco con la peluria; stivaletti neri di cuoio consumato
Deve sembrare un pupazzo VERO fotografato da vicino: niente plastica liscia, niente aspetto da cartone 3D.
Altezza dagli stivali al pomello: 2,0 unità. Piedi a z=0. Guarda verso -Y (verso la camera).

## La macchina e il palazzo
- Il palazzo è un mobile altissimo di legno smaltato blu, a sezione aperta come una casa delle bambole: una colonna di stanze
  una sopra l'altra, ogni apertura ha gli angoli arrotondati come lo schermo di un telefono. Si vede sempre una stanza intera e un pezzo di quelle sopra e sotto.
- A sinistra, in primo piano, il robottino su una pedana di legno. Accanto a lui un argano da teatro: ruota dentata, catena che sale lungo il mobile, manovella col manico di legno.
- Stanze (oggetti veri in miniatura, luce calda dentro ogni stanza):
  1. **Novità**: un vecchio tostapane di smalto che fa saltare fuori giornali piegati al posto del pane; pila di giornali; un campanello. Sui giornali solo righe finte, nessuna parola leggibile.
  2. **Scoperte**: un telescopio di ottone su treppiede puntato verso un piccolo pianeta di feltro con l'anello, appeso a un filo; scala a pioli; mappa del cielo sul muro.
  3. **Cose assurde**: un frigorifero anni '50 aperto con dentro una spiaggia vera: sabbia che esce sul pavimento, mare, palma, ombrellone a righe bianche e blu, sedia a sdraio minuscola.

## Le tre immagini da fare
- **S1 · l'aggancio (primo fotogramma e copertina).** Il robottino ci guarda, una mano sulla manovella, l'altra alzata col palmo verso di noi, come a dire "fermo". Il palazzo dietro sta già scorrendo. Testo in alto: «Riposa il pollice. / Scorro [io].»
- **S2 · la fatica.** Il robottino tira la manovella con tutto il corpo inclinato all'indietro, occhi strizzati; nel palazzo c'è la stanza del frigorifero con la spiaggia. Testo: «Le cose / [assurde].»
- **S3 · il finale.** Si è fermato, accaldato: il coperchio sollevato con uno sbuffo di vapore, spuntano i capelli. Il mobile dietro è chiuso da due ante blu. Testo: il logo «Scopri AI» vero (`brand/logo/ufficiale/`, versione bianca), sotto l'insegna «[Segui]» e la riga «Ogni giorno scorriamo noi per te.»

## Testi
- Font **Google Sans Flex** ExtraBold (file in `carousels/2026-12-23-reel-motion-scopri/fonts/`), mai altri font.
- Lettere vere, spesse, di legno smaltato bianco, appoggiate alla parete sopra il palazzo o appese, con la loro ombra. La parola fra [ ] sta su una targa bianca con il testo blu #2340FF.
- Si devono leggere a colpo d'occhio su un telefono: altezza delle maiuscole almeno 70 px su 1920. Accenti e apostrofi giusti.

## Luce e camera
- Una luce principale calda, a 45° da sinistra e dall'alto, che fa l'unica ombra forte. Riempimento freddo a 1/6. Un controluce piccolo che stacca il coperchio dal fondo. Ombra di contatto sotto ogni cosa che tocca terra.
- Obiettivo fra 70 e 85 mm, a fuoco l'occhio più vicino, solo il fondo leggermente morbido.
- Protagonista largo almeno il 30% dell'immagine in S1 e S2.
- Colori: blu #2340FF, crema, bianco smalto, nero; luce calda nelle stanze. Il blu resta il blu del marchio (niente viola).
- Prova del grigio: in bianco e nero il robottino si deve staccare dal fondo.

## Vietato
- Vetro e cromo astratti (al proprietario non piacciono), neon, viola, coriandoli, grafica gialla, aspetto di plastica.
- Le cose degli esempi della guida: la mascotte arancione a scatola, il pianetino, lo skateboard, le matrioske, la pesca sulla Luna.
- Loghi o nomi di aziende. Scritte leggibili oltre ai testi qui sopra.

## Regole tecniche
- Blender 5.2.6 come modulo Python: `/tmp/claude-0/s/338458521755/scratchpad/tre-d/venv/bin/python script.py` (import bpy). Solo CPU, 4 core: Cycles, denoiser OPENIMAGEDENOISE. Tempi misurati: 1080×1920 a 32 campioni circa 30 s, a 96 circa 55 s.
- Bozze piccole (540×960, 16–24 campioni). **Un solo render alla volta** sul computer: ogni render parte con `flock /tmp/claude-0/s/338458521755/scratchpad/tre-d/render.lock ...`. I comandi lunghi vanno in background o spezzati: nessun comando in primo piano oltre 100 s.
- Il codice va in `blender/`, le immagini di prova nella cartella temporanea `/tmp/claude-0/s/338458521755/scratchpad/tre-d/<ruolo>/`, quelle finali in `prove/`.
- Un proprietario per file: robot.py lo scrive solo chi fa il robot, scena.py solo chi fa la scena, foto.py solo chi fa le foto.
- `blender/robot.py` espone `build(pose=None)`: costruisce il robottino nella scena corrente e restituisce un dizionario di oggetti. Chiavi di pose (tutte facoltative):
  `loc`, `rot_z`, `lean` (inclinazione del corpo in gradi, avanti/indietro e di lato), `head` (pitch, yaw, roll), `lid` (dx, dz, tilt), `hair` (True/False),
  `eyes` ("open", "squint", "happy"), `look` (dx, dz), `mouth` ("smile", "open", "effort"), `glove_l`, `glove_r` = {"pos": (x,y,z), "rot": (x,y,z), "shape": "open" | "grip"}.
  Le braccia sono molle costruite lungo una curva dalla spalla al polso: qualunque posizione del guanto funziona.
- `blender/scena.py` espone `build(rooms=[...], scroll=0.0, doors=False, crank_angle=0)` e scrive `blender/contratto.json` con: posizione del robottino (`robot_loc`), centro e raggio della manovella, posizione del manico per ogni angolo (formula), camera consigliata. Finché il robot non è pronto usa un manichino 0,95×0,7×2,0.
- Niente commit: li fa chi coordina.
