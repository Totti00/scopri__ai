# Note · ChatGPT non è Google: 10 prompt per farlo ragionare con te (FINALE, 23/12/2026)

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

## Scelte del proprietario (23/12)
Stile **tweet**, copertina **A** (Sam Altman con l'icona di ChatGPT), esce **oggi**.

## File
- Slide finali: `exports/slide-01.png` … `slide-12.png`. Copertine non scelte: `exports/copertina-b.png` e `copertina-c.png`. La versione Electric Mono, non pubblicata, è in `exports/electric-mono/`.
- `prompts.json` è l'unica fonte dei testi. Per rifare tutto, dalla cartella del post: `node genera-schede-tweet.mjs`, poi dalla cartella del progetto `python3 strumenti/tweet.py carousels/2026-12-23-prompt-chatgpt-ragiona/tweet.json`, poi `node genera-pdf.mjs`.
- `pubblicazione/10-prompt-chatgpt.pdf`: il PDF per chi commenta «RAGIONA» (7 pagine alte e strette, si legge dal telefono, testo copiabile, un esempio per ogni prompt). Lo manda il proprietario in privato; il testo da incollare è in `pubblicazione/04-messaggio-privato.txt` (attenzione: `publish-pack.py` cancella i `.txt` di quella cartella, quindi va riscritto se si rilancia).
- `strumenti/tweet.py` ha due opzioni in più, che non cambiano i post vecchi: `"corpo"` per il titoletto delle slide interne e `"sfumato": false` per le copertine disegnate da noi (`format/6-stile-tweet.md`).

## Dubbi
- **Foto di Sam Altman:** licenza CC BY 2.0, chiede di citare l'autore. Per questo in caption c'è «📷 Foto: Steve Jurvetson (CC BY 2.0)». Il titolo non è una sua frase e non è tra virgolette.
- I prompt sono provati con Claude, non dentro ChatGPT.

## Musica consigliata
Lo-fi tranquillo, strumentale, per far leggere i prompt. Nessuno è in `brand/musica-usata.md` né già consigliato. Da controllare che siano nella libreria di Instagram.
1. **L'indécis – Soulful** (morbida e calda: la prima scelta)
2. **Birocratic – Tony's Belated Breakfast** (più allegra)
3. **Sleepy Fish – Leaf Contour** (la più calma)
Se tra le canzoni di tendenza (↗) c'è un lo-fi strumentale, ha la precedenza.

## Orari
Oggi, mercoledì 23/12, alle **15:30** (l'ora dei post di prompt).
