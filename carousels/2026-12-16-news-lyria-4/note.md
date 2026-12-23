# Note — Reel Lyria 4 (bozza, 16/12/2026)

Solo Reel, niente carosello. Scelta del proprietario: notizia 4, testo r2.

## Le quattro versioni
| Versione | File | Testo | Video |
|---|---|---|---|
| Classica A | `reel.json` → `reel-anteprima.png` | sopra «Google la chiama «il Nano Banana della musica»» · titolo «Ora una canzone / si cambia *a parole*» | 10,0 → 28,4 s (18,4 s): "Extend a track" + "Genre swap" (UK Garage, R&B, Island Pop) |
| Classica B | `reel-b.json` → `reel-b-anteprima.png` | sopra «Lyria 4, il «Nano Banana della musica» di Google» · titolo «Stessa canzone, / *un altro genere*» | 16,1 → 28,4 s (12,3 s): solo "Genre swap" |
| Tweet A | `tweet.json` → `reel-tweet-anteprima.png` | r2: «Google la chiama «il *Nano Banana* della musica». Ora una canzone si cambia a pezzi, a parole. È Lyria 4.» (3 righe) | come classica A, finestra 16:9 |
| Tweet B | `tweet-b.json` → `reel-tweet-b-anteprima.png` | r2, uguale | come classica B, finestra 16:9 |

- Le classiche sono 1:1 intere (`"formato": "originale"`). Le tweet usano la finestra 16:9 (taglio al centro del quadrato: il contenuto sta nel mezzo e si vede tutto) per tenere «🔔 Segui Scopri AI»; con la 4:5 si vedrebbe più video ma l'invito sparirebbe.
- Il pezzo si ferma a 28,4 s, prima di "Lyric translation" (28,5–46 s, testi in francese, portoghese e spagnolo: poco "a pezzi") e del cartello finale (46–51 s). Il video intero (51,1 s) uscirà come `reel-completo.mp4` nel finale.
- Scartati come inizio: 0–3 s (titolo "Introducing Lyria 4", cartello di Google) e 3–9,5 s (forma d'onda grigia, la parte colorata dell'allungamento arriva a 9,5–10 s).

## Audio
- **Il Reel regge solo con l'audio originale**: la musica è il punto. Il video ha l'audio (AAC stereo 48 kHz, media -17,7 dB, picco 0 dB), `"audio": true` nelle classiche; `tweet.py` lo tiene da solo. Nel finale **niente musica di Instagram** sopra. Dentro il pezzo scelto l'audio è sempre pieno (cala solo a 15 s per un attimo, al cambio di scena: nella versione A si sente il passaggio, è voluto).
- Musica consigliata: nessuna, audio originale (regola del 22/10/2026).

## Frase «Nano Banana della musica»
- **Confermata, è di Google**: blog ufficiale («the Nano Banana for music») e post di @Google («Think Nano Banana, but for music»); la riportano come frase di Google Music Business Worldwide e Digital Trends. Il testo r2 resta com'è.
- Chi non conosce Nano Banana (l'AI di Google per le foto) potrebbe non capire: nel tweet la parola è in lilla, ma non viene spiegata. Se serve, in caption si può aggiungere «(l'AI di Google che modifica le foto)»: la caption ora non lo dice per restare sotto i 450 caratteri.

## Disponibilità in Italia: NON verificata
- Google non dà la lista dei paesi di Flow Music (flowmusic.app). Il cartello del video dice «la disponibilità varia per regione, può essere limitata ai maggiorenni, può servire un abbonamento». Nell'app Gemini: solo abbonati Google AI Ultra (Android Authority, Digital Trends). Da qui (server negli USA) il sito risponde con paese "US", quindi non si può provare.
- **Da fare prima di pubblicare**: il proprietario apre flowmusic.app dall'Italia con il suo account Google. Se funziona, in caption «(in Italia da verificare)» diventa «anche in Italia»; se no, «in Italia non ancora».
- Non scrivere "gratis": prezzo non dichiarato.

## Caption
- `caption-reel.txt` in stile tweet (chiusura "Tu cosa ne pensi?", fonte, invito): `caption_check.py --stile tweet --formato reel` → CAPTION PRONTA (398 caratteri, prima riga 114).
- Se il proprietario sceglie una classica, va spostato l'invito prima delle "Fonti:" (nel controllo classico le fonti devono essere l'ultima cosa prima degli hashtag).
- Invito: «📩 Mandalo a un amico che suona» (quello del menu).

## Orario
- Reel **oggi 16/12/2026 alle 20:00** (il video di Google è uscito ieri alle 19:04).

## Come è stato fatto
- `reel.py` e `tweet.py` lanciati con `/usr/bin/python3`. `tweet.py --anteprima` scrive `reel-anteprima.png`: rinominata in `reel-tweet-anteprima.png` / `reel-tweet-b-anteprima.png` e rimessa a posto la classica.
- Cautela: il video dice «Screen images simulated. Sequences shortened.»: le schermate sono una dimostrazione di Google, non registrazioni reali del programma.
- 16/12, dopo il finale: il proprietario ha scelto il video da 0 a 28,4 s (con il titolo «Lyria 4» di Google all'inizio, prima della traduzione dei testi) e come copertina il fotogramma a 1,5 s con «Lyria 4». tweet.json aggiornato; reel.mp4 tagliato da reel-completo.mp4 con dissolvenza audio di 0,8 s in fondo.
