# Note — Reel Freefall (bozza, 16/12/2026)

Solo Reel, senza carosello. Richiesta diretta del proprietario ("devo assolutamente fare un reel").

## Cosa può farci una persona normale (dal README ufficiale)
- **Gratis** il programma (licenza MIT, a codice aperto). Si scarica come app (DMG) o con una riga nel Terminale.
- **Solo Mac con chip Apple** (M1 e successivi), macOS 14 o più recente; **Intel no**. Windows e Linux "in anteprima".
- L'app **non è firmata da Apple**: la prima volta bisogna fare "Apri comunque" in Impostazioni > Privacy e sicurezza.
- **Serve un'AI che lo guidi**: una chiave di OpenAI, Anthropic, Gemini, OpenRouter (si paga a consumo), oppure l'abbonamento ChatGPT tramite Codex CLI, oppure un modello sul proprio Mac con Ollama o LM Studio (gratis, ma serve un Mac potente). La modalità "Demo" senza chiave è solo una prova registrata.
- Funziona anche in Italia (Skydive invece qui c'è solo con Business Premium).
- L'autore stesso scrive "a bit messy": è una versione di prova. Cybernews avverte: vede tutto lo schermo, attenzione a password e dati.
- I "30 minuti" sono un racconto dell'autore, non verificato: nei testi è sempre attribuito a lui.

## Video
Unico video originale: l'animazione di 7,6 s del post di @WalidBou07 (e del README). È una dimostrazione animata, non una registrazione dello schermo vera; 600×600 (si vede un po' morbida ingrandita), **senza audio**: musica strumentale da mettere su Instagram.
Musica consigliata: strumentale elettronica leggera, tipo "lo-fi tech" o synth pop dalla libreria di Instagram.
Orario: stasera alle 20:00 (format/5-reel.md).

## Versioni
- `reel.json` — classico, video da 0,4 s alla fine (7,2 s, con il cartello finale "Freefall").
- `reel-b.json` — classico, da 0,4 s per 5 s (senza cartello finale, gira in loop).
- `tweet.json` — finestra 4:5 (si vede tutto il video, ma niente «Segui Scopri AI» sotto).
- `tweet-b.json` — finestra 16:9 con «Segui Scopri AI»; la scritta "You talk./It clicks." in alto e il fondo della finestra sono tagliati.

## Versione motion graphics (16/12/2026, richiesta del proprietario)
"In stile tweet A, un motion graphics con in mezzo il video del creatore di Freefall."
- `reel-motion.mp4` — 1080×1920, 30 fps, H.264, **20,0 s**, **senza audio** (la musica la mette il proprietario). Cornice del Tweet A (profilo, stesso testo di `tweet.json`) con la **finestra 16:9** (y 690–1298), così sotto c'è «🔔 Segui Scopri AI» + «Ogni giorno l'AI che funziona davvero». Anteprima: `reel-motion-anteprima.png` (primo fotogramma); 6 fotogrammi: `reel-motion-fotogrammi.jpg` (1,5 · 4,4 · 7,5 · 10,5 · 16,8 · 19,5 s).
- Sorgente in `motion/`: `motion.template.html` (testi e animazioni, funzione `render(t)`), `render.cjs` (Playwright, un fotogramma alla volta → ffmpeg), `build.py` (rifà tutto: `python3 carousels/2026-12-16-news-freefall/motion/build.py`; `--prova 0,8,16` solo PNG di prova; `--solo-montaggio` riusa `motion/finestra.mp4` se cambia solo il testo sopra). `motion/gif/` e `motion.html` li rigenera `build.py` (cancellati per non pesare).
- Scaletta: 0–2,8 s card «OpenAI Skydive – Gli parli e usa il Mac al posto tuo» (già piena al primo fotogramma, onda della voce che si muove) · 2,8–5 s «Un programmatore l'ha rifatto… / …usando proprio Skydive / «In 30 minuti», racconta lui» · 5–12,5 s la GIF del creatore **intera** (tutti i 7,5 s, quadrato 576×576 non tagliato, angoli arrotondati) con ai lati «Tu parli…» e «…e lui clicca» (traduzione di "You talk. / It clicks.") · 12,6–17,6 s tre card: «Gratis e open source» (Codice aperto: chiunque può vederlo e usarlo), «14 mila stelle su GitHub» con contatore (I "mi piace" dei programmatori, in meno di 2 giorni), «Con ChatGPT, Claude o Gemini» con i loghi (oppure con un'AI che gira sul tuo Mac) · 17,6–20 s logo Freefall che "cade" dall'alto + «Gratis · solo Mac con chip Apple» / «M1 o successivi, macOS 14 o più recente».
- Loghi veri (ammessi dal 16/12): Freefall dal repository ufficiale (`assets/freefall-logo-dark.png`), OpenAI, Claude, Gemini, Apple da Simple Icons. Niente volti. Il nome dell'autore e il link GitHub (che contiene il suo nome) non sono nel video: l'autore resta solo in "Fonti".
- Stelle: «14 mila» = badge shields.io del 16/12 ~12:00, repository creato il 15/12 → "in meno di 2 giorni" (non "in un giorno": non è verificato). Se si pubblica più tardi la cifra resta vera (le stelle possono solo salire).
- Dubbi: "Gratis" vale per il programma; l'AI che lo guida può essere a pagamento (chiave OpenAI/Anthropic/Gemini) o gratis sul Mac: lo dice la caption, nel video no. La GIF è 600×600: nel riquadro 576 px resta nitida.
