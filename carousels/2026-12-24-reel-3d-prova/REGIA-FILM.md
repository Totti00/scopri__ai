# Regia del film «Riposa il pollice. Scorro io.» (bozza in movimento)

15,2 secondi in ciclo, 1080×1920. Animato "a due" come la stop-motion: 15 pose al secondo, ognuna tenuta 2 fotogrammi (30 al secondo). 228 pose, da 0 a 227; dopo la 227 si torna alla 0 senza stacco.
Camera ferma per tutto il film (quella di `foto.py`): l'azione è il robottino, il palazzo che scorre e il cartello.
Tutti i tempi stanno in un solo file, `blender/tempi.json`: niente numeri di tempo sparsi nel codice.

## La storia in una frase
Un robottino minuscolo scorre al posto tuo tutte le novità sull'AI, fatica sempre di più, crolla, e appena suona il campanello ricomincia.

## Scene (secondi)
I secondi qui sotto sono quelli della prima stesura; quelli veri stanno in `tempi.json`. Dopo la revisione: D dura 0,2 s in più, il finale con «Segui» 0,6 s in più.
**A · 0,0–2,4 · «Riposa il pollice. / Scorro [io].»** Il titolo si legge già alla posa 0.
- 0,0: il palazzo corre verso l'alto veloce (circa 2 stanze al secondo, mosso), lui gira la manovella a ritmo, il corpo segue il giro.
- 0,5: ci nota. Prima gli occhi, poi la testa, poi il busto.
- 0,8–1,2: alza il guanto, palmo verso di noi: «fermo». Il palazzo frena e si ferma con un piccolo rimbalzo; il coperchio traballa due pose dopo. Posa tenuta fino a 2,0.
- 2,0–2,4: abbassa la mano, torna alla manovella, prende la rincorsa al contrario.

**B · 2,4–4,8 · «Le novità / sull'[AI].»** (testo da confermare; prima era «Le [novità].»)
- Un giro di manovella: il palazzo sale di una stanza e si ferma sul tostapane. Il cartello si ribalta sul suo asse orizzontale (3 pose) e mostra il testo nuovo.
- 3,3: il tostapane scatta, i giornali volano in alto ad arco. Uno esce dalla stanza e gli atterra in testa, sul coperchio (3,9). Lui guarda in su. Tenuta.

**C · 4,8–7,2 · «Le [scoperte].»**
- Altro giro, il giornale cade. Il telescopio ruota e si allunga da solo, il pianeta dondola sul filo, le stelle oscillano.
- Lui si sporge verso la stanza, occhi spalancati (bocca aperta). Tenuta.

**D · 7,2–10,4 · «Le cose / [assurde].»**
- 7,2–8,3: la manovella è bloccata. Tira, trema, si butta all'indietro con tutto il corpo (posa di S2).
- 8,4: cede di colpo. Il palazzo sale di una stanza, supera il punto e torna. La porta del frigo si spalanca, la sabbia scivola fuori.
- 9,0–9,6: il pallone da spiaggia esce, rimbalza due volte sulla pedana e gli rimbalza sul coperchio, che si storce. Lui barcolla.

**E · 10,4–14,4 · logo, «[Segui]», «Ogni giorno scorriamo noi per te.»**
- 10,4–10,9: le ante si chiudono con un colpo. Lui scivola a sedere (posa di S3).
- 11,0: il cartello si ribalta sul logo. 11,4: il coperchio salta su con lo sbuffo, spuntano i capelli.
- 11,6–12,0: il secondo cartello («Segui» e la riga) scende dall'alto e dondola. Tutto leggibile e quasi fermo fino a 13,5.
- 13,6–14,4: un sussulto (suona il campanello), il coperchio ricade, si rialza, afferra la manovella; il secondo cartello risale, le ante si aprono, il cartello si ribalta sul titolo, il palazzo riparte e raggiunge la velocità della posa 0.

## Come deve muoversi
- Pose chiare, tenute almeno 6 pose (12 fotogrammi) nei momenti importanti: chi guarda deve poterle leggere.
- Ogni gesto ha una piccola rincorsa (2–3 pose al contrario) e un assestamento. Mai movimenti a velocità costante.
- Le parti non partono insieme: occhi, poi testa (2 pose dopo), poi busto e braccia; coperchio e molle arrivano per ultimi e oscillano.
- Peso: quando tira si sposta il bacino e i piedi si puntano; quando cade, il corpo si schiaccia un poco (non più del 6%).
- Il guanto resta attaccato al manico a ogni angolo della manovella. Catena, ruota e palazzo si muovono insieme: un giro intero = una stanza.
- Tremolio da stop-motion quasi invisibile: rotazioni casuali sotto 0,4 gradi, e solo sul pupazzo.
- Il palazzo che scorre è mosso (motion blur vero); il robottino e le scritte sono sempre nitidi.
- Ogni titolo resta leggibile almeno 1,6 secondi.

## Vietato
Quello che è vietato in `REGIA.md`. In più: niente oggetti che si attraversano, niente movimenti di camera, niente testo nuovo.
