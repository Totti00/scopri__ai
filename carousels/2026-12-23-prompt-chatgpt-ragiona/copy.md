# ChatGPT non è Google: 10 prompt per farlo ragionare con te

_Copy in italiano · formato: statico · 12 slide (copertina + 10 prompt, uno per slide + chiusura) · FINALE del 23/12/2026: stile tweet, copertina A_

**In una frase:** per chi scrive a ChatGPT una riga e riceve risposte buone per chiunque: 10 prompt pronti che lo fanno ragionare con te; l'azione è commentare «RAGIONA» per avere il PDF. **Struttura:** lista (copy guide §6), i più forti per primi; ogni slide mette la domanda pigra («Invece di…») accanto al prompt giusto.

Spunto (regola 7): post Instagram di startupgeeks_ita (link in `notizie/2026-12-23.md`, sezione 5). Presi il tema e il formato; prompt, titoli, ordine e grafica sono nostri. In più di loro: la riga «Invece di», la riga «Usalo per», il prompt 3 (fai le prove generali), il 6 (scarta le idee banali) e il 7 (tre pareri).

I testi dei prompt stanno in `prompts.json` (unica fonte per slide e PDF; `*così*` = parole in evidenza).

## Copertine
**Tweet** (`exports/tweet/`)
- **A:** ChatGPT non è Google. 10 prompt per farlo *ragionare* con te · **Visual:** foto vera di Sam Altman al TED (aprile 2025) con l'icona di ChatGPT.
- **B:** Non scrivere più così a ChatGPT: usa questi *10 prompt* · **Visual:** «Dammi un consiglio», «Fammi un piano», «Dammi delle idee» barrati.
- **C:** Smetti di fare domande a ChatGPT: *fattele fare* · **Visual:** chat ricostruita (senza logo) in cui è l'AI a fare le domande.

**Electric Mono** (`exports/`)
- **A:** kicker «ChatGPT non è Google» · 10 prompt per farlo *ragionare* con te · **Visual:** la stessa foto, con il logo di ChatGPT.
- **B:** kicker «10 prompt da copiare» · Smetti di scrivere *«fammi un piano»* · **Visual:** riquadro di scrittura con «Fammi un piano» barrato.
- **C:** kicker «10 prompt per ChatGPT» · Smetti di fare domande: *fattele fare* · **Visual:** la stessa chat della C tweet.

## I dieci prompt

### 02 — 1. Fatti fare *le domande*
- **Invece di:** «Dammi un consiglio»
- **Prompt:** Voglio [OBIETTIVO]. Prima di rispondere fammi 5 domande, una alla volta, per capire la mia situazione. Poi dammi un consiglio su misura e dimmi cosa ti manca per esserne sicuro.
- **Usalo per:** cambiare lavoro, comprare casa, stare in forma

### 03 — 2. Smonta *la tua idea*
- **Invece di:** «Ti piace la mia idea?»
- **Prompt:** La mia idea è questa: [IDEA]. Niente complimenti. Dimmi i 5 motivi per cui può andare male, dal più grave al meno grave. Per ognuno spiegami come posso verificarlo questa settimana, senza spendere quasi niente.
- **Usalo per:** un'attività, un grosso acquisto, un trasloco

### 04 — 3. Fai *le prove generali*
- **Invece di:** «Cosa dico al capo?»
- **Prompt:** Devo parlare con [PERSONA] di [ARGOMENTO]. Fai tu la sua parte: rispondi come farebbe davvero, anche se è scomodo. Una battuta alla volta. Quando scrivo STOP, dimmi dove ho sbagliato e come dirlo meglio.
- **Usalo per:** un aumento, un colloquio, il padrone di casa

### 05 — 4. Parti *dalla fine*
- **Invece di:** «Fammi un piano»
- **Prompt:** Voglio [RISULTATO] entro [DATA]. Parti da quel giorno e torna indietro fino a oggi: cosa deve essere pronto, settimana per settimana? Segnami il punto in cui rischio di più e la prima cosa da fare domani.
- **Usalo per:** un esame, un matrimonio, un viaggio

### 06 — 5. Scegli *tra due cose*
- **Invece di:** «Meglio questo o quello?»
- **Prompt:** Devo scegliere tra [A] e [B]. Chiedimi cosa conta di più per me, poi confrontali in una tabella con un voto per ogni punto. Dimmi quale sceglieresti e cosa ti farebbe cambiare idea.
- **Usalo per:** due telefoni, due case, due lavori

### 07 — 6. Scarta *le idee banali*
- **Invece di:** «Dammi delle idee»
- **Prompt:** Mi servono idee per [COSA]. Scrivi prima le 5 più scontate, quelle che verrebbero in mente a tutti, e scartale. Poi dammene altre 5, diverse tra loro, per [PERSONA E BUDGET]. Quale proveresti per prima?
- **Usalo per:** un regalo, una cena, il nome di un negozio

### 08 — 7. Senti *tre pareri*
- **Invece di:** «Cosa ne pensi?»
- **Prompt:** Il mio problema: [PROBLEMA]. Rispondi come tre persone diverse: [UN ESPERTO], uno scettico e uno che ci è già passato. Un parere breve a testa. Poi dimmi su cosa non sono d'accordo e a chi daresti retta.
- **Usalo per:** rifare il bagno, un'auto usata, la scuola dei figli

### 09 — 8. Fatti *interrogare*
- **Invece di:** «Spiegami questa cosa»
- **Prompt:** Voglio capire [ARGOMENTO] partendo da zero. Spiegamelo un pezzo alla volta, con esempi di tutti i giorni. Dopo ogni pezzo fammi una domanda e aspetta la risposta. Se sbaglio, rispiegamelo in un altro modo.
- **Usalo per:** il mutuo, l'inglese, i compiti dei figli

### 10 — 9. Crea *un'abitudine*
- **Invece di:** «Motivami»
- **Prompt:** Voglio [ABITUDINE], ma dopo pochi giorni mollo. Niente frasi motivanti: creami un metodo. La versione da 2 minuti, il momento giusto della giornata, cosa fare se salto un giorno e un controllo ogni domenica.
- **Usalo per:** camminare, leggere, mettere via dei soldi

### 11 — 10. Vai *oltre il riassunto*
- **Invece di:** «Riassumi questo testo»
- **Prompt:** Leggi questo testo: [TESTO]. Non riassumerlo. Dimmi le 3 idee che contano, cosa dà per scontato, cosa non torna e cosa posso fare da domani. Per ogni punto copia la frase esatta da cui lo prendi.
- **Usalo per:** un preventivo, un articolo, la mail del condominio

### 12 — Chiusura
- **Titolo:** Vuoi i *10 prompt* in PDF? · **Pulsante:** 📥 Commenta «RAGIONA» · in fondo: 🔔 Seguici per non perdere i prossimi prompt

## Caption
Testo in `pubblicazione/01-caption.txt` (da `publish.json`).
