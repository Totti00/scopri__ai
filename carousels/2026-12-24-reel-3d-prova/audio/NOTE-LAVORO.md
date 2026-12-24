# Suono del film 3D
- **Idea:** la manovella è un carillon. La melodia ha 48 note, 8 per ogni giro: suona solo quando il robottino gira, si ferma quando si ferma, si inceppa quando fatica, scappa via quando la manovella cede.
- **Stanze:** ognuna ha la sua musichetta (telescrivente per le novità, celesta e aria per le scoperte, marimba da spiaggia per le cose assurde). Quando le ante si chiudono, la musica della spiaggia si soffoca e tace.
- **Robottino:** parla con una trombetta con la sordina, senza parole.
- **Tempi:** letti da `../blender/tempi.json`: se cambia un tempo del film, si rilancia `python3 suono.py` e il suono si riallinea. Le azioni dei rumori sono scritte in pose dentro `suono.py`, con i tempi della prima bozza: la funzione `N_` li porta a quelli di adesso.
- **Strumenti:** `synth.py` della cartella dello zoom infinito (tutto generato dal codice, nessun campione, nessun problema di diritti).
- **Misure:** −14 LUFS, picco −1,25 dB, il ciclo si chiude senza scatto. Nessuno lo ha ancora ascoltato: va sentito dal proprietario.
