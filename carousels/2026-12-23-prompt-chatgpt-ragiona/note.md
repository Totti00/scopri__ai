# Note · ChatGPT non è Google: 10 prompt per farlo ragionare con te (BOZZA, 23/12/2026)

## Da dove nasce
Richiesta del proprietario: «Voglio fare un post così», con il post di startupgeeks_ita (link in `fonti.md`). Presi tema e formato. Il loro post è già in italiano: nessuna frase copiata, prompt riscritti per la vita di tutti i giorni (il loro parla a chi fa impresa). Nostri: la riga «Invece di», la riga «Usalo per», i prompt 3, 6 e 7.

## Prove dei prompt (regola 3, controllo interno)
Eseguiti davvero il 23/12, ognuno in una conversazione nuova, con un modello Claude piccolo (se funziona con quello, funziona anche con i più grandi). **Non provati dentro ChatGPT**: da qui non si può usare.

| N. | Caso provato | Esito |
|---|---|---|
| 1 | Commessa di 43 anni che vuole cambiare lavoro | 5 domande, una alla volta; poi un consiglio su misura (diploma di ragioneria → ufficio, senza lasciare il posto) e l'elenco di cosa manca. Buono. |
| 2 | Piadineria a domicilio in un paese di 6.000 abitanti | 5 rischi in ordine, ognuno con una verifica gratis (sondaggio nel gruppo del paese, telefonata al SUAP). Buono. |
| 3 | Chiedere un aumento al capo | Il capo risponde in modo scomodo ma realistico; dopo STOP dice gli errori e una frase migliore. Buono. |
| 4 | Teoria della patente entro il 15 febbraio | Piano a ritroso per settimane, punto a rischio (le feste) e prima cosa da fare domani. Buono. |
| 5 | Auto usata a benzina o elettrica a noleggio | Chiede cosa conta, tabella con i voti, scelta e cosa la cambierebbe. I prezzi sono stime, e lo dice. Buono. |
| 6 | Regalo di Natale per il padre, 50 euro | Scarta vino, cravatta e pantofole; poi 5 idee diverse. Buono. |
| 7 | Bagno da rifare con 6.000 euro | Idraulico, scettico e chi ci è già passato: pareri davvero diversi, poi su cosa non sono d'accordo. Buono. |
| 8 | Mutuo fisso e variabile | Un pezzo alla volta; alla risposta sbagliata cambia esempio. Buono. |
| 9 | Camminare 30 minuti al giorno | Metodo completo, senza frasi motivanti. Dopo la prova il finale è stato accorciato: «un controllo ogni domenica» al posto di «come vedere i progressi ogni settimana» (stesso senso, non riprovato). |
| 10 | Lettera inventata di un amministratore di condominio | Ha trovato da solo che la rata scade prima dell'assemblea che deve approvare i lavori, citando le due frasi. Il migliore. |

## Due stili (regola dei post di prompt)
- **Tweet:** `exports/tweet/` (12 slide, copertine a = `slide-01.png`, b, c). Si rifà con `node genera-schede-tweet.mjs` e `bash anteprima-tweet.sh`.
- **Electric Mono:** `exports/` (12 slide, copertine a = `slide-01.png`, b, c). Si rifà con `python3 genera.py && npm run export && node export-copertine.mjs && PATH=/usr/bin:$PATH npm run previews`.
- `strumenti/tweet.py` ha due opzioni in più, che non cambiano i post vecchi: `"corpo"` per il titoletto delle slide interne e `"sfumato": false` per le copertine disegnate da noi.

## Dubbi
- **Foto di Sam Altman:** licenza CC BY 2.0, chiede di citare l'autore. Per questo in caption c'è «📷 Foto: Steve Jurvetson (CC BY 2.0)». Il titolo non è una sua frase e non è tra virgolette.
- Il PDF con i 10 prompt si fa nel finale: lo manda il proprietario a chi commenta «RAGIONA».
- Copertine B e C: chat ricostruite da noi, senza logo; le risposte sono un esempio.

## Orari
Da decidere: oggi, oppure venerdì 25/12 alle 15:30 (il posto fisso dei prompt).
