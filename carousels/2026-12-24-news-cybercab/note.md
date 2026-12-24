# Note — Reel Tesla Cybercab (stile tweet, versione A)

## Scelta del proprietario
Tweet A (`tweet.json`), caption `caption-reel.txt` approvata senza modifiche.

## File
- `reel.mp4`: 1080×1920, 51,6 s, video intero con audio originale, 33,9 MB.
- `reel-completo.mp4`: identico a `reel.mp4` (nessun taglio).
- `reel-copertina.jpg`: fotogramma a 0:15.
- Caption: `caption_check.py` dice CAPTION PRONTA (435 caratteri, 4 hashtag).

## «Segui Scopri AI»: finestra cambiata rispetto all'anteprima
- Con la finestra 4:5 (alta 864) dell'anteprima approvata l'invito non ci sta.
- Usata la finestra 16:9 (alta 608), opzione già prevista da `tweet.py` (non modificato), con `verticale` 0.36: ora «🔔 Segui Scopri AI» e la riga sotto ci sono.
- Effetto sul video: l'arrivo e l'auto di lato si vedono interi; nei primi piani della seconda parte si perde un po' di più sopra e sotto.
- `reel-tweet-anteprima.png` mostra ancora la finestra 4:5. Per tornarci: in `tweet.json` `"finestra": "auto"`, `"verticale": 0.3`, poi rilanciare `tweet.py` (senza il «Segui»).

## Pubblicazione (a mano)
- Orario consigliato: 20:00.
- Audio: quello originale del video; non serve aggiungere musica.
- Immagine vera: non serve «Info sull'AI».

## Dubbi aperti
- Tesla non dice se durante la consegna c'era un'auto di scorta o un controllo a distanza: scrivere solo «senza nessuno a bordo».
- The Verge letto dal ricercatore, da qui non si apre.
