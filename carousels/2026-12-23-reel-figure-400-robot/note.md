# Note — Reel Figure, 400 robot (solo Reel, senza carosello)

**NON PUBBLICATO.** Bozza scartata dal proprietario il 23/12 alle 10:01: «Non mi piace. Lasciamo stare oggi» (motivo non detto). Per la regola 6 l'argomento non è mai uscito.

## Bozza (23/12)
- Titolo del proprietario: «400 robot umanoidi imparano a caricare la lavastoviglie» (aveva scritto «imparare», corretto in «imparano»).
- Video intero (16,6 s) in tutte le versioni.
  - Classica A (`reel.json`): video orizzontale; «400 robot umanoidi» nella riga piccola, riquadro su «la lavastoviglie».
  - Classica B (`reel-b.json`): video verticale; riquadro su «Imparano».
  - Tweet A (`tweet.json`): video orizzontale; «400 robot umanoidi» evidenziato.
  - Tweet B (`tweet-b.json`): video verticale; «imparano» evidenziato; senza l'invito «Segui Scopri AI» (finestra 4:5).
- Tweet: `"adatta": "contain"` in tutte e due, il video si vede intero. Nella B il riempimento 4:5 tagliava testa oppure mani e lavastoviglie.
- Il video da 16,6 s non ha audio (tutte e due le versioni, orizzontale e verticale). Due strade, sceglie il proprietario:
  1. la musica la mette lui su Instagram (brani qui sotto);
  2. la musica originale di Figure, presa dal suo video lungo da 0:42,9 a 0:59,5: in quel pezzo non ci sono voci (controllato). Mandata una prova con la tweet A. I video già con questa musica sono in `media/figure-copertina-desktop-musica.mp4` e `media/figure-copertina-verticale-musica.mp4` (non vanno su GitHub). Per rifarli: `ffmpeg -i media/figure-copertina-desktop.mp4 -ss 42.90 -t 16.56 -i media/figure-the-loop-lungo.mp4 -map 0:v:0 -map 1:a:0 -c:v copy -af "afade=t=in:d=0.02,afade=t=out:st=15.7:d=0.86" -c:a aac -b:a 192k -ar 48000 -t 16.56 media/figure-copertina-desktop-musica.mp4`. Non sappiamo se il brano ha dei diritti: Instagram potrebbe togliere l'audio.
- I colori quasi in bianco e nero sono dell'originale di Figure, non un nostro filtro.
- Uscita consigliata: 20:00.

## Musica (strumentale, controllare che ci sia su Instagram)
- Gesaffelstein – Pursuit
- Vitalic – La Rock 01
- Röyksopp – Eple

## Caption
- Già pronta in bozza (`caption-reel.txt`, CAPTION PRONTA). «Nessuno lo fa ancora bene» è il giudizio di TechRadar: Figure non dà numeri su quanto ci riescono.
