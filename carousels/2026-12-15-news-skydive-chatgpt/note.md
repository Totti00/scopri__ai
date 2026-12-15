# Note — Skydive (15/12/2026)

## Decisione finale del proprietario (15/12/2026)
- **Niente carosello**: si pubblica **solo il Reel A tweet**. Le slide del carosello (`exports/`, `pubblicazione/`) restano come bozza non pubblicata.
- **Reel A tweet** (`reel-tweet.json` → `reel.mp4`, `reel-copertina.jpg`): lo spot di OpenAI **intero** (2:20) **con l'audio originale**. L'audio è stato preso dal flusso ufficiale Vimeo dello spot (1255049710) e unito al video in `media/spot-audio.mp4` (il primo download era senza audio). Copertina del Reel al secondo 110,7 (lo schermo con il codice e la sfera colorata).
- **Invito a seguire sotto il video** (nuovo, deciso il 15/12/2026 e messo in `strumenti/tweet.py`): «🔔 Segui Scopri AI» in grassetto 44 px, bianco, centrato, senza pulsante; sotto «Ogni giorno l'AI che funziona davvero» in grigio, 32 px.
- Il video intero non è tagliato, quindi non c'è `reel-completo.mp4`. Per l'invio al proprietario c'è una copia ricompressa con l'audio (`exports/invio/reel.mp4`, sotto i 30 MB).
- I primi secondi dello spot sono lenti (lui che scende le scale); il momento più forte è verso 1:48. Lo ha scelto intero il proprietario.

## Taglio del Reel (15/12/2026, chiesto dal proprietario: «la parte migliore, che inizi bene, intenso e diretto»)
Analisi dello spot: tagli di scena con `ffmpeg select='gt(scene,0.22)'`, parlato dai sottotitoli automatici di Vimeo, pause della voce misurate sull'audio.
- **Taglio A, consigliato** (`reel.mp4`, 21,9 s, da `reel-tweet.json` con `media/spot-taglio-a.mp4`): dallo spot 1:34,7 (primo fotogramma dell'inquadratura col codice e la sfera, in una pausa della voce) a 1:56,7. Cinque comandi a voce, ognuno con il risultato subito sullo schermo: «più dinamica» → «rossi e blu» → «falla impazzire, ruotala» → «That is what I'm talking about» → «una griglia con quattro sfere» (le quattro sfere compaiono a 1:53,5 dello spot, 18,8 s nel Reel).
- **Taglio B** (`reel-taglio-b.mp4`, 23,6 s, da `reel-tweet-taglio-b.json` con `media/spot-taglio-b.mp4`): uguale, ma parte 1,7 s prima, da 1:33,1, con «Open the shader tool»: si vede ChatGPT che apre il programma da solo. Primo fotogramma meno forte (un documento).
- **Finale**: la voce dopo le quattro sfere («Take this and make a three-second screen recording…», da 1:54,0) è tolta: dall'1:53,95 l'audio sfuma in 0,5 s nel finale vero della musica dello spot (2:16,19–2:19,40), così le quattro sfere restano a schermo 3 secondi e la musica chiude da sola. Nessuna parola tagliata a metà.
- Comando usato (A; per B inizio 93.07): `ffmpeg -i media/spot-audio.mp4 -filter_complex "[0:v]trim=start=94.745:end=116.66,setpts=PTS-STARTPTS[v];[0:a]atrim=start=94.745:end=113.95,asetpts=PTS-STARTPTS,afade=t=in:d=0.08[a1];[0:a]atrim=start=136.19:end=139.40,asetpts=PTS-STARTPTS[a2];[a1][a2]acrossfade=d=0.5:c1=qsin:c2=qsin,afade=t=out:st=21.67:d=0.25[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 12 -c:a aac -b:a 256k media/spot-taglio-a.mp4`, poi `python3 strumenti/tweet.py <cartella>/reel-tweet.json`.
- **Versione intera** (2:20): `reel-completo.mp4` (da `reel-tweet-completo.json`), non va su GitHub.

# Carosello (finale, poi scartato dal proprietario)

## Correzioni del proprietario applicate
1. **Nome nel titolo di copertina:** «SKYDIVE: GLI PARLI / E CHATGPT / *MUOVE IL MOUSE*» (3 righe, come l'esempio del proprietario). In `tweet.json` ci sono spazi unificatori tra «e ChatGPT» e dentro «muove il mouse», altrimenti il programma andava a capo dopo «E».
2. **Modello o funzione?** Verificato sulla pagina OpenAI (openai.com/index/meet-skydive/, letta il 15/12/2026): «Skydive is a **new interface** for your computer that turns words into actions» e «use the **feature**»; funziona grazie ai modelli della famiglia GPT-6 (GPT-6.1 Terra). Quindi **non è un modello ma una funzione di ChatGPT**: in slide 2 e in caption c'è «Skydive è la nuova funzione di ChatGPT, non un nuovo modello». Il titolo nomina solo «Skydive» (nessun errore).
3. **Copertine alternative** con Skydive nel titolo: b «SKYDIVE: GLI PARLI / E CHATGPT / MUOVE IL MOUSE» + Photoshop; c «SKYDIVE: PARLI AL MAC / E CHATGPT / MUOVE IL MOUSE» + spot; d «SKYDIVE DI CHATGPT: / TI MOSTRA DOVE CLICCARE» + Photoshop; e «SKYDIVE: CHATGPT USA / IL MAC 10 VOLTE / PIÙ VELOCE» + totali della prova (sono PNG ferme: se il proprietario ne sceglie una, si rifà la slide-01.mp4 copiando il titolo in `tweet.json`).
4. **Video di OpenAI dichiarato:** slide 2 «nel video di OpenAI apre le app…»; slide 5 «Per ora, dice OpenAI, in Italia…» (l'immagine è la fine dello spot con il logo OpenAI ben visibile). Slide 4 diceva già «Lo dice OpenAI».

## Dubbi rimasti
- «Più di 10 volte più veloce» è la frase di OpenAI («speeds over 10× faster»); i dettagli della pagina sono 17×/26× sul tempo di reazione e circa 5× sui compiti completi (2 minuti invece di 11). In slide 4 restano i clic al minuto che si vedono nel video (12 contro 322).
- Disponibilità: Pro fuori da UE, Regno Unito e Svizzera; Business Premium ovunque. Per l'Italia quindi solo Business Premium, solo Mac; Windows «soon».
- Slide-01: video di 10 s (dal 53,5 s dello spot), le versioni intere in `exports/slide-NN-completo.mp4`. Tutti gli MP4 senza audio.
- Nessun fotomontaggio: l'etichetta «Info sull'AI» non serve.

## Musica consigliata
Solo strumentali, mai suggerite prima (controllati `brand/musica-usata.md` e le note dei post), artisti diversi dall'ultimo post (Mansell, Kiasmos, Richter):
1. **Stephan Bodzin – Powers of Ten** (techno melodica che sale, tiene il ritmo delle slide video).
2. **Rone – Bye Bye Macadam** (elettronica luminosa, aria «futuro gentile» come lo spot).
3. **Ólafur Arnalds – Saman** (pianoforte calmo, se si vuole un tono più tranquillo).

## Orari consigliati
- Martedì 15/12/2026 alle **18:30–19:30** (notizia di ieri sera); in alternativa **12:30–13:30**. Se esce anche il Reel, a distanza di qualche ora o il giorno dopo.

## Reel (bozza, costruttore-reel, 15/12/2026)
Quattro versioni, tutte con "Skydive" nel titolo (richiesta del proprietario). I file `tweet*.json` sono del carosello: non c'entrano col Reel.
| Versione | JSON | Anteprima | Programma | Video |
|---|---|---|---|---|
| A classica | `reel.json` | `reel-anteprima.png` | `strumenti/reel.py` | spot, da 108,7 s per 13,8 s: lo schermo con il codice e le sfere colorate che diventano quattro |
| B classica | `reel-b.json` | `reel-b-anteprima.png` | `strumenti/reel.py` | photoshop, da 7,25 s per 8,2 s: freccia sullo strumento giusto, poi il fumetto che diventa verde |
| A tweet | `reel-tweet.json` | `reel-tweet-anteprima.png` | `strumenti/tweet.py` | spot, da 108,7 s per 13,8 s (come la A classica) |
| B tweet | `reel-tweet-b.json` | `reel-tweet-b-anteprima.png` | `strumenti/tweet.py` | spot, da 74,6 s per 12 s: mappa del percorso, lui che parla, la mail scritta da ChatGPT |

- Attenzione: `tweet.py` scrive sempre `reel-anteprima.png` / `reel.mp4` / `reel-copertina.jpg`, qualunque sia il nome del JSON. Nel finale si costruisce solo la versione scelta, quindi non c'è conflitto; nella bozza le anteprime tweet sono state rinominate subito.
- I video OpenAI non hanno audio: la musica strumentale la mette il proprietario su Instagram.
- Lo spot è pubblicità di OpenAI: le scene sono un esempio dell'azienda (la caption dice "Nel video ufficiale").
- Caption del Reel: `caption-reel.txt`, ✅ CAPTION PRONTA (reel, stile tweet, 424 caratteri).
