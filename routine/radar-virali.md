# Routine: radar dei virali (ogni giorno 13:00, 19:00, 23:00)

**Scopo:** arrivare prima dei concorrenti sulle notizie e sui video che esplodono durante il giorno (deciso il 15/12/2026).
Il caso da cui è nata: il video «Bohemian Rhapsody da un solo beep» con GPT-6.3 Astra. Ethan+ lo ha pubblicato su X il 13/12 alle 17:39; @ai__facile ha pubblicato il suo Reel il 14/12 alle 13:58, 20 ore dopo. Noi non l'avevamo trovato. Bastava vederlo la sera del 13 o la mattina del 14.

Gli orari seguono X: i post di AI esplodono soprattutto con gli orari americani (pomeriggio e sera da noi). La ricerca completa delle 07:45 (`ricerca-notizie.md`) resta com'è.

Il regista lavora **da solo, senza agenti**, per essere veloce e consumare poco. Da `routine/README.md` segue solo "Prima di tutto" (repository, ora italiana con `TZ=Europe/Rome date`, `CLAUDE.md`).

## 1. Cerca solo ciò che è nuovo (ultime 12 ore)
0. **Elenco dal Mac** (`routine/radar-mac.md`): il file più recente in `notizie/mac/`, fatto mezz'ora prima con Agent-Reach. È la fonte principale per X (post di tutte le lingue, già con visualizzazioni, like, ora e link del video), poi Reddit e YouTube.
   - Se ci sono righe «⚠️» con NEED_LOGIN (login scaduto), mettilo nella notifica anche se non ci sono allerte, una volta al giorno.
   - Se il file più recente ha più di 24 ore, il Mac è spento o fermo: scrivilo nella notifica del giro delle 13:07, una volta al giorno.
1. **Reddit**, con l'API ufficiale: `python3 strumenti/reddit.py 12 300`. Se dice "Reddit saltato" (mancano le chiavi), si va avanti con il resto.
2. **Hacker News**: `python3 strumenti/hacker-news.py 12 150`.
3. **Sale stampa**: le novità uscite da stamattina (OpenAI `openai.com/news/rss.xml`, blog.google, Anthropic, Meta, Apple, Microsoft, NVIDIA, xAI, Mistral, DeepSeek). Un lancio grosso nel pomeriggio (la mattina americana) è proprio quello su cui arrivare primi.
4. **Ricerca web** in modo `extended` (quello fresco): 3–5 ricerche sui virali delle ultime ore. Esempi: «<modello o prodotto uscito in questi giorni> viral demo», «AI video viral today», «x.com <prodotto> demo». I modelli e i prodotti del momento sono nel file `notizie/` di oggi o di ieri.
5. **Ogni post di X trovato** passa da `python3 strumenti/numeri-x.py <link>`: numeri veri, ora, video. Se il post cita un altro post, l'originale è quello. Se è una pagina che raccoglie notizie o un concorrente (es. @ai__facile), si risale all'autore.

X dal cloud non si cerca (chiede il login) e non si legge da siti che lo copiano: i post di X arrivano dall'elenco del Mac, da Hacker News, dalle testate e dalla ricerca web.

**Lingue:** si cerca in tutte le lingue; la notifica, le proposte e i post sono sempre in italiano (deciso il 15/12/2026). I testi dei post stranieri si traducono e si adattano, mai copiati.

## 2. Quando scatta l'allerta (servono tutte e tre)
- **È fresca:** uscita da meno di 12 ore (meglio meno di 6).
- **Corre:** almeno uno di questi numeri.
  - Post di X: almeno 300 mila visualizzazioni o 5 mila like.
  - Reddit: almeno 1.000 voti, oppure 200 voti all'ora in un subreddit grande.
  - Hacker News: almeno 400 punti.
  - Oppure un lancio ufficiale che interessa a tutti (un nuovo ChatGPT, Gemini, iPhone…).
- **Fa per noi:** interessa o incuriosisce una persona normale (`CLAUDE.md`, "Di cosa parliamo") e non l'abbiamo già fatta (`archivio/`, `carousels/`, i file in `notizie/`).

Al massimo 3 allerte per giro, le più forti.

## 3. Se c'è un'allerta
1. **Verifica** (`CLAUDE.md` regola 1 e `fonti.md`, "Storie virali"):
   - post originale con link, account, data e numeri presi dal post;
   - seconda fonte di livello 1 o 2, se c'è già. Se non c'è ancora, si racconta solo ciò che il post mostra («Un utente ha usato … per …»), mai come fatto accertato;
   - per i progetti fatti dalle persone con l'AI il video si prende dal post originale e l'autore va solo in "Fonti".
2. **Scrivi** in `notizie/AAAA-MM-GG.md` (crealo se non c'è) la sezione «Radar HH:MM». Per ogni allerta: link originale, autore, ora, numeri, seconda fonte (o «solo il post»), link MP4, gancio, proposta e orario.
   - La proposta di solito è un **Reel in stile tweet**: testo di al massimo 3 righe sopra il video vero, e sotto il video l'invito «🔔 Segui Scopri AI», che mette `strumenti/tweet.py`.
   - L'orario è il prima possibile, anche la sera stessa.
3. **Commit e push** come in `routine/README.md`.
4. **Notifica** con `PushNotification`. La prima frase dice la notizia e i numeri; poi la proposta, e alla fine «Rispondi «vai» e preparo subito il Reel».
5. 🛑 **Fermati** e aspetta la risposta del proprietario.

## 4. Dopo il «vai»: una sola fermata, per arrivare primi
Qui la bozza si salta.
1. `costruttore-reel` in modo `finale`, stile tweet, con il testo proposto, nella cartella `carousels/AAAA-MM-GG-news-<argomento>/`. Se il proprietario ha chiesto il carosello, lavora anche `costruttore-post` in modo `finale`.
2. Consegna come nella Fase C di `routine/README.md`: file e ricevuta «CAPTION PRONTA».
3. Le correzioni si fanno dopo, se il proprietario le chiede.

## 5. Se non c'è niente
Niente notifica e niente commit: la routine finisce in silenzio.

## Come si crea la routine (lo fa il proprietario, una volta)
Non basta mandare il testo in una chat: così il radar gira una volta sola. Va creata un'attività programmata:
1. https://claude.ai/code/routines → **New task** (o **New**). Se chiede «Local» o «Cloud», scegli **Cloud**; se chiede, **Set up manually**.
2. **Name**: `Scopri AI · Radar`.
3. **Instructions** (o **Prompt**): il testo qui sotto.
4. **Trigger** → **Schedule** → ogni giorno alle **13:07** (qualche minuto dopo l'ora tonda: le partenze all'ora esatta possono tardare). Il **+** aggiunge solo altri tipi di avvio, non altri orari: gli altri due orari si mettono dopo, al punto 8.
5. **Repository**: `Totti00/scopri__ai`.
6. **Cloud environment**: lo stesso della routine «Scopri AI · Ricerca notizie».
7. **Create**, poi **Run now** per provarla subito (se non trova niente non scrive: il giro si vede nella **History**).
8. **Tre orari in una routine:** apri la routine → menu accanto al nome → **Edit** → nello **Schedule** scegli **Custom**.
   - Se la riga comincia con `CRON_TZ=Europe/Rome`, cambia solo le ore: `CRON_TZ=Europe/Rome 7 13,19,23 * * *`.
   - Se ci sono solo cinque campi (ore in UTC), prova prima `CRON_TZ=Europe/Rome 7 13,19,23 * * *`; se non lo accetta, scrivi `7 12,18,22 * * *` (13:07, 19:07, 23:07 con l'ora solare) e dal 28/03/2027, con l'ora legale, cambialo in `7 11,17,21 * * *`.
   - Salva con **Save changes** e controlla che il prossimo giro mostrato sia giusto. Se proprio non va, si crea la routine tre volte, una per orario.

Testo:
```
Sei il regista della pagina Instagram Scopri AI (@scopri__ai), rubrica "radar". Scrivi sempre in italiano.
Lavori nel repository GitHub Totti00/scopri__ai. Se la cartella /home/user/scopri__ai non esiste, aggiungi il repository con add_repo (owner "Totti00", repo "scopri__ai", access "push") e clonalo in /home/user/scopri__ai. Poi fai git pull origin main.
Segui alla lettera routine/radar-virali.md (se le regole del repository dicono qualcosa di diverso da questo messaggio, valgono le regole del repository).
Fai commit e push direttamente su main (git push origin HEAD:main): ti autorizzo io. Se il push su main viene rifiutato, usa il ramo della sessione e scrivimi il nome del ramo.
Se trovi un'allerta, mandami la notifica con la proposta e FERMATI ad aspettare il mio «vai»; poi prepara il Reel finale e mandami il pacchetto con la ricevuta "CAPTION PRONTA".
Se non trovi niente, non mandarmi niente e non fare commit. Non pubblicare nulla su Instagram: pubblico io.
```

**Perché «push su main» nel testo:** senza, ogni giro salva il lavoro su un ramo a parte (`claude/…`) e le altre routine, che partono da `main`, non lo vedono. Per lo stesso motivo la stessa riga va aggiunta anche al testo della routine delle 07:45.

**Chiavi di Reddit:** dal 2025 Reddit dà le chiavi della sua API solo per la moderazione, quindi `strumenti/reddit.py` per ora dice «Reddit saltato». X, Reddit e YouTube si leggono dal Mac del proprietario con Agent-Reach: `routine/radar-mac.md`.
