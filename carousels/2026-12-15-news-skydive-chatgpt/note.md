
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
