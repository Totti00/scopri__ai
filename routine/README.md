# Routine automatiche: il regista e la squadra

Le routine sono sessioni di Claude che partono da sole a un orario fisso. Ogni routine fa da **regista**: non costruisce da sola, fa lavorare la squadra di agenti (decisa il 15/10/2026) e parla con il proprietario.

| Quando (ora italiana) | Rubrica | File della rubrica |
|---|---|---|
| Ogni giorno 07:45 | `news` (news lampo, se c'è una notizia da 4–5) | `ricerca-notizie.md` |
| Ogni giorno 13:07, 19:07, 23:07 | `radar` (video e notizie che esplodono in giornata; avvisa solo se c'è qualcosa: 15/12/2026) | `radar-virali.md` |
| Mac del proprietario 07:00, 12:30, 18:30, 22:30 | elenco da X, Reddit e YouTube con Agent-Reach, mezz'ora prima delle routine | `radar-mac.md` |
| Mac del proprietario, ogni minuto | fabbrica di immagini con Draw Things: genera le immagini che chiedono i costruttori (dal 15/12/2026) | `immagini-mac.md` |
| Mac del proprietario, lunedì 07:15 | numeri di Instagram dei post degli ultimi 60 giorni → `registro/post.csv` (dal 17/12/2026) | `../registro/README.md` |
| Lunedì 10:55 | `statistiche`: lo `statistico` studia i numeri e aggiorna la memoria del selezionatore; niente menu (dal 17/12/2026) | `statistiche-lunedi.md` |
| Venerdì 08:50 | `prompt` (uscita 15:30) | `prompt-venerdi.md` |
| Domenica 14:50 | `curiosita` (uscita 21:00) | `curiosita-domenica.md` |
| Domenica 17:50 | `settimana` (uscita lunedì 08:00) | `news-settimana.md` |

## La squadra (`.claude/agents/`)
| Agente | Fase | Scrive |
|---|---|---|
| `ricercatore` | 1. Ricerca contenuti | `notizie/AAAA-MM-GG.md` → "1. Ricerca" |
| `analista` | 2. Analisi | → "2. Analisi" (fonti, gancio, media, voto) |
| `selezionatore` | 3. Menu | → "3. Menu" (tante opzioni + un consiglio; sceglie il proprietario) |
| `costruttore-post` | 4. Costruzione post | `archivio/<cartella>/`: bozza, poi slide, caption, testo alternativo, fonti, note |
| `costruttore-reel` | 5. Costruzione Reel (solo se scelto) | `carousels/<slug>/`: `reel.json` e `reel-b.json` (classici) e `tweet.json` e `tweet-b.json` (stile tweet, sempre: 24/10/2026) con le anteprime, poi `reel.mp4`, `reel-completo.mp4`, `caption-reel.txt` |
| `statistico` | Il lunedì: i numeri | `registro/report/AAAA-MM-GG.md` e «Cosa dicono i numeri» nella memoria del `selezionatore` |

**Modello, memoria e controllo** (17/12/2026):
- ogni agente ha nell'intestazione il suo modello (`model`, `effort`): Opus per `analista` e `selezionatore`, che giudicano; Sonnet per gli altri. Se la qualità di un agente cala, si rimette `model: opus`;
- il `selezionatore` ha una memoria (`memory: project` → `.claude/agent-memory/selezionatore/MEMORY.md`): le scelte del proprietario le scrive il regista (Fermata 1), i numeri lo `statistico`;
- i costruttori hanno un controllo automatico quando finiscono (`.claude/hooks/controllo-consegna.py`): se il pacchetto finale è incompleto li rimanda al lavoro una volta; se resta un problema lo scrive in `controllo-consegna.txt` nella cartella del post (Fase C).

**La pubblicazione la fa il proprietario**, a mano. Nessun agente pubblica.

Gli agenti si chiamano con lo strumento Agent (`subagent_type` = nome dell'agente). Se in questa sessione non compaiono, usa `general-purpose` con il prompt: "Leggi `/home/user/scopri__ai/.claude/agents/<nome>.md` e segui quelle istruzioni. Data: … Rubrica: … Cartella: … Modo: …".
Con `general-purpose` non valgono modello, memoria e controllo automatico dell'intestazione: il `selezionatore` legge comunque la sua memoria (lo dice il suo file) e il controllo lo fai tu alla Fase C.
Gli agenti non fanno commit e non parlano con il proprietario: lo fa il regista.

## Prima di tutto
1. **Repository.** Se `/home/user/scopri__ai` non esiste, aggiungi il repository con `add_repo` (owner `Totti00`, repo `scopri__ai`, accesso `push`) e clonalo lì. Poi `git pull origin main`.
   I commit vanno su `main` (`git push origin HEAD:main`): il testo di ogni routine lo deve dire esplicitamente, altrimenti la sessione salva su un ramo `claude/…` che le altre routine non vedono (15/12/2026).
2. **Data e ora.** Usa sempre l'ora italiana: `TZ=Europe/Rome date`.
3. **Leggi** `CLAUDE.md`, `calendario.md` e il file della rubrica qui sopra.

## Fase A — ricerca, analisi, scelta (da sola)
1. `ricercatore` → poi `analista` → poi `selezionatore`, uno dopo l'altro (ognuno usa il lavoro del precedente).
2. Commit e push di `notizie/AAAA-MM-GG.md`.
3. Manda al proprietario il **menu in versione corta** (lo prepara il `selezionatore`): per ogni notizia titolo, voto e i 3 titoli di copertina (a, b, c), gli schemi di carosello, **animato sì/no** (28/12/2026), l'invito e il consiglio. Anche nei giorni senza notizie da 4–5: il consiglio sarà "oggi niente", ma decide lui. Chiedi: **"Cosa scegli? Rispondi con un codice (es. "2 b storia", oppure "2 b storia animato" se vuoi ogni slide in movimento), mescola pure, oppure "niente"."**

### 🛑 Fermata 1 — aspetta la risposta del proprietario
Non costruire niente finché non risponde. Scrivi la sua scelta in `notizie/AAAA-MM-GG.md`, sezione "4. Scelta del proprietario" (notizia, titolo, tipo di carosello, stile, animato sì/no, eventuali modifiche). Aggiungi anche una riga in fondo a «Ultime scelte» di `.claude/agent-memory/selezionatore/MEMORY.md`, come le altre: `- GG/MM · consiglio <codice> → <scelta>`, con «(uguale)» se ha preso il consiglio, anche quando sceglie «niente» (dal 17/12/2026). Poi commit e push. Se chiede altre opzioni, rifai il menu con il `selezionatore`. Se dice "niente", finisci.

## Fase B — bozza (dopo la scelta)
1. `costruttore-post` (modo `bozza`, con lo **slug** `AAAA-MM-GG-<rubrica>-<argomento>`) e, **solo se il proprietario ha scelto un Reel**, `costruttore-reel` (modo `bozza`, stessa cartella) **in parallelo**. Se ha scelto "solo Reel", lavora solo il `costruttore-reel`. Il costruttore del post usa lo stile scelto dal proprietario: tweet (`strumenti/tweet.py`, quello che preferisce dal 23/10/2026) oppure la skill `scopri-carousel`. **Se ha scelto «animato»** (28/12/2026) diglielo in chiaro: stile carosello, ogni slide un MP4 da scorrere a mano, non un Reel. Se ha scritto «tweet animato», resta il tweet con un video vero in più slide possibile, e nel messaggio della bozza scrivi quali slide restano ferme. Testi completi in `carousels/<slug>/copy.md`, slide statiche esportate, copertine alternative.
2. Commit e push.
3. Manda al proprietario (SendUserFile): `exports/contact-sheet.jpg`, le copertine alternative (`exports/copertina-*.png`), le anteprime del Reel se c'è (sempre tutte e quattro: `reel-anteprima.png`, `reel-b-anteprima.png`, `reel-tweet-anteprima.png`, `reel-tweet-b-anteprima.png`) e i testi di `copy.md` in versione corta (titolo e testo di ogni slide, caption). Se ha scelto «animato», ricorda in una riga che la bozza è ferma e che il movimento arriva con il pacchetto finale. Se il post usa immagini generate sul Mac, dillo in una riga (e se qualcuna sembra una foto vera, ricorda di attivare "Info sull'AI"); se il Mac non ha risposto, dillo e spiega cosa hai usato al suo posto. Chiedi: **"Va bene così? Dimmi quale copertina e quale Reel, e cosa cambiare."**

### 🛑 Fermata 2 — aspetta l'approvazione e le correzioni
Un sì chiaro ("va bene", "approvato") approva tutto quello che non viene citato: applica le modifiche chieste e vai avanti, senza richiedere l'approvazione.

## Fase C — post e Reel finali
1. `costruttore-post` (modo `finale`) e, se c'è il Reel, `costruttore-reel` (modo `finale`) **in parallelo**, passando a ognuno tutte le correzioni.
2. Controlla tu il risultato (contact sheet, qualche fotogramma degli MP4 e del Reel) con `brand/controllo-finale.md`. Se nella cartella del post c'è `controllo-consegna.txt`, il controllo automatico ha trovato qualcosa che il costruttore non ha sistemato: sistemalo tu, oppure scrivilo nel messaggio finale.
3. Segna il post nel registro (dal 17/12/2026): `python3 strumenti/statistiche.py segna carousels/<slug> voto=<voto dell'analista> "consiglio_seguito=<sì | in parte | no | fuori menu>"` (`registro/README.md`). Poi commit su `main` con autore `Claude <noreply@anthropic.com>` e push (se la rete fallisce riprova fino a 4 volte). Se il push su `main` viene rifiutato, fai push sul ramo della sessione (`git push -u origin HEAD:<ramo>`) e scrivi al proprietario il nome del ramo. I video sorgente (`media/*.mp4`) e i `*-completo.mp4` non vanno su GitHub (`.gitignore`).
4. **Consegna il pacchetto** con SendUserFile (status `proactive`):
   - le slide di `carousels/<slug>/exports/` (`slide-NN.png` / `.mp4`) e i `slide-NN-completo.mp4`;
   - se c'è il Reel: `reel.mp4`, `reel-completo.mp4` e `reel-copertina.jpg`;
   - i file di `carousels/<slug>/pubblicazione/` (caption, testi alternativi, commenti fissati) e `caption-reel.txt`.
   Un file oltre i 30 MB non si può inviare: ricomprimilo con `ffmpeg -i in.mp4 -c:v libx264 -crf 25 -an -movflags +faststart out.mp4`.
5. **Messaggio finale** in italiano, breve: cosa è pronto, quando pubblicare carosello e Reel, musica consigliata, eventuali dubbi, e le **ricevute delle caption** (carosello e Reel), per esempio:
   `✅ CAPTION PRONTA · carosello · notizia — 1092/2200 caratteri · 5 hashtag · invito: 📩 Mandalo a … · domanda: sì · fonti: sì`
   Se una caption non è PRONTA, rilancia `npm run publish` dopo averla corretta; se resta un avviso, scrivi quale e perché.

## Limiti
- Mai pubblicare su Instagram: lo fa il proprietario.
- Se una regola di `CLAUDE.md` non si può rispettare (per esempio mancano 2 fonti), non si pubblica: lo si scrive al proprietario.
- Se il proprietario chiede una modifica che vale anche per il futuro, aggiorna il file delle regole giusto (`CLAUDE.md`, `brand/`, `format/` o l'agente in `.claude/agents/`) e fai commit.
