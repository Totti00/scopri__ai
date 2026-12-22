# Note — OpenAI, Google e Anthropic: 9 novità in 7 giorni (finale, 22/12/2026)

## Da fare alla pubblicazione
- **Attivare «Info sull'AI» su Instagram**: la copertina è un fotomontaggio AI con una persona (regola 4). La scritta «Fotomontaggio» è già sulla slide.
- **Orario:** mercoledì 23/12 alle **08:00**.
- **Fissare il commento** «Dove trovarle» (`pubblicazione/03-commento-fissato-1.txt`).
- Per le slide con un video si caricano gli MP4, non i PNG con lo stesso numero.

## Decisione del proprietario (22/12)
- Copertina **a**, nessun'altra modifica. Ha chiesto dell'audio della copertina, ha ricevuto anche la versione con l'audio originale e ha scelto la **copertina muta** (`exports/slide-01.mp4`, come tutte le altre slide).

- Slide 4: ha chiesto il video al posto della foto. Trovato su X (@googledevs), messo il pezzo in cui il robot cammina.

## Dubbi
- **Copertina:** non si sa chi ha fatto il montaggio né chi è l'uomo in giacca. Il titolo parla delle aziende, non di lui, e non gli mette in bocca niente.
- **Copertina, diritti:** la scena originale è della diretta di Crossmauz (2022), citato in caption. Resta il rischio che Instagram la tolga.
- **1 · 3D Builds:** in beta e a pagamento. L'unicorno è fatto con Fable 5.2, non con Opus 5.6.
- **2 · ChatGPT:** lo spot è recitato (la slide lo dice).
- **4 · Puzzle:** è una prova dell'azienda, con parti velocizzate. Il video dice che Opus 5.5 «was stopped by an action limit»: a 24 pezzi l'ha fermato il limite di azioni della prova. Nel piano gratis c'è Sonnet 5.6, non Opus.
- **5 · Gioco:** «ti mangi la casa» viene dalla pagina di OpenAI. Nel video, dopo la casa, si vedono anche il paese e il porto.
- **8 · Matematica:** solo la parte del «rango», e i matematici non hanno ancora confermato. Se arriva una smentita prima della pubblicazione, la slide va tolta (e il titolo diventa «8 novità»).
- **9 · Google Vids:** Google non dice se i 25 video sono al mese o in tutto.
- **Slide 4:** le scritte «Hero walk & wave» e «1.3×» sono del video originale di Google, non nostre.

## Scelte della bozza
- **Copertina:** il fotogramma più forte è a 22,9 s (pugno alzato, volto pulito sopra la sfumatura, laser), ma da lì alla fine restano solo 2 secondi. Per questo il video è rimontato: 22,9 s → fine, poi 17,57 s → 22,9 s (buio, fiamma, laser). Si richiude senza stacco. Niente secondi 3–8 (adesivo «HYPE»). Provati anche 18,3, 19,2 e 20,4 s: a 18,3 il volto cade nella sfumatura, a 19,2 è in controluce (usato per la copertina b), a 20,4 un laser lo copre.
- **Testi:** nella bozza nessuno accorciato; poi il regista ha ritoccato le slide 4 e 5 e due righe della caption. Stanno tutti in 4 righe. Aggiunti spazi che non vanno a capo (`\u00a0`) per non lasciare parole sole nell'ultima riga.
- **Titoletti ritoccati:** «8 · 896 pagine…» si poteva leggere «8.896 pagine», ora è «8 · Ben 896 pagine di matematica»; «9 · 25 video AI gratis» ora è «9 · Fino a 25 video AI gratis».
- **Inizi spostati:** slide 3 da 38,9 a 39,75 s (prima si vedeva la scena del tubo), slide 8 da 0 a 1,6 s (barra vuota), slide 10 da 38 a 43,95 s (modulo pieno di testo in inglese).

## Per rifare i file
- I video in `media/` non vanno su GitHub (`.gitignore`). Gli altri si riscaricano dai link di `fonti.md`. Due li abbiamo fatti noi: `openai-896-pagine.mp4` si rifà con `python3 media/fai-896-pagine.py`, `copertina-ballo-giro.mp4` così, dalla cartella del post:
```bash
ffmpeg -y -i media/copertina-ballo.mp4 -filter_complex "[0:v]split=3[a][b][c];[a]trim=start_frame=687:end_frame=689,setpts=PTS-STARTPTS[a1];[b]trim=start_frame=688,setpts=PTS-STARTPTS[b1];[c]trim=start_frame=527:end_frame=687,setpts=PTS-STARTPTS[c1];[a1][b1][c1]concat=n=3:v=1:a=0,fps=30,format=yuv420p[v]" -map "[v]" -an -c:v libx264 -crf 12 -preset slow -movflags +faststart media/copertina-ballo-giro.mp4
```
- `slide-01-completo.mp4` (fatto) non esce da solo, perché il giro viene usato intero. Per rifarlo: in una cartella temporanea, `tweet.json` con la sola copertina e `"media": "media/copertina-ballo.mp4"` senza `inizio`; il suo `slide-01.mp4` (25 s) è la versione completa. **Tra 3 e 8 s si vede l'adesivo «HYPE»**: evitare quei secondi se si taglia un altro pezzo.

## Musica consigliata
Una cosa o l'altra, non insieme: copertina con il suo audio originale, oppure copertina muta + un brano dalla musica di Instagram, che vale per tutto il post.
1. **AGONY – Demon Mode** (prima scelta): è la musica originale della copertina, hardcore, circa 200 battiti al minuto. Copertina muta + questo brano dalla musica di Instagram, se c'è. Riconosciuta da Shazam in 3 pezzi, 1 della copertina e 2 della clip originale del 2022: https://www.shazam.com/track/664721073/demon-mode. La versione «2025» con Flerian è su Apple Music e Deezer, non esplicita.
   - Dubbio: le uscite ufficiali trovate sono dal 2023 in poi, la clip è del 2022.
   - Da ascoltare prima: non abbiamo controllato se nel pezzo scelto c'è una voce (di regola solo strumentale).
2. **Darude – Sandstorm** (strumentale): la più riconoscibile, va con laser e fiamma. Partire da dove entra il ritmo pieno.
3. **Digitalism – Zdarlight** (strumentale): elettronica carica, synth che cresce.

Nessuna è in `brand/musica-usata.md`, e nessuno di questi artisti è nei post precedenti. Da controllare nella libreria di Instagram.

## Musica usata
Da scrivere quando il proprietario sceglie (anche in `brand/musica-usata.md`).

## Controllo finale (`brand/controllo-finale.md`)
- Fotogrammi di inizio, metà e fine di ogni MP4 guardati: testi fermi e interi, immagini intere, nessun nero all'inizio.
- Tutti i file sotto i 30 MB (`slide-06-completo.mp4` ricompresso con crf 21).
- Un solo invito, uguale in chiusura e in caption; 🔔 Seguici solo sull'ultima slide; niente contatore, niente fonti sulle slide.
- Fuori lista, voluto: titolo di copertina in 3 righe (regola dello stile tweet) e nessuna slide «In breve» (nello stile tweet si chiude con la chiusura).
