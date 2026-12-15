# Routine: radar dei virali (ogni giorno 13:00, 19:00, 23:00)

**Scopo:** arrivare prima dei concorrenti sulle notizie e sui video che esplodono durante il giorno (deciso il 15/12/2026).
Il caso da cui è nata: il video «Bohemian Rhapsody da un solo beep» con GPT-6.3 Astra. Ethan+ lo ha pubblicato su X il 13/12 alle 17:39; @ai__facile ha pubblicato il suo Reel il 14/12 alle 13:58, 20 ore dopo. Noi non l'avevamo trovato. Bastava vederlo la sera del 13 o la mattina del 14.

Gli orari seguono X: i post di AI esplodono soprattutto con gli orari americani (pomeriggio e sera da noi). La ricerca completa delle 07:45 (`ricerca-notizie.md`) resta com'è.

Il regista lavora **da solo, senza agenti**, per essere veloce e consumare poco. Da `routine/README.md` segue solo "Prima di tutto" (repository, ora italiana con `TZ=Europe/Rome date`, `CLAUDE.md`).

## 1. Cerca solo ciò che è nuovo (ultime 12 ore)
1. **Reddit**, con l'API ufficiale: `python3 strumenti/reddit.py 12 300`. Se dice "Reddit saltato" (mancano le chiavi), si va avanti con il resto.
2. **Hacker News**: `python3 strumenti/hacker-news.py 12 150`.
3. **Sale stampa**: le novità uscite da stamattina (OpenAI `openai.com/news/rss.xml`, blog.google, Anthropic, Meta, Apple, Microsoft, NVIDIA, xAI, Mistral, DeepSeek). Un lancio grosso nel pomeriggio (la mattina americana) è proprio quello su cui arrivare primi.
4. **Ricerca web** in modo `extended` (quello fresco): 3–5 ricerche sui virali delle ultime ore. Esempi: «<modello o prodotto uscito in questi giorni> viral demo», «AI video viral today», «x.com <prodotto> demo». I modelli e i prodotti del momento sono nel file `notizie/` di oggi o di ieri.
5. **Ogni post di X trovato** passa da `python3 strumenti/numeri-x.py <link>`: numeri veri, ora, video. Se il post cita un altro post, l'originale è quello. Se è una pagina che raccoglie notizie o un concorrente (es. @ai__facile), si risale all'autore.

X da qui non si cerca (chiede il login) e non si legge da siti che lo copiano: i post di X arrivano da Reddit, Hacker News, le testate e la ricerca web.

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
Su claude.ai crea una nuova routine con:
- lo stesso repository e lo **stesso ambiente** della ricerca delle 07:45;
- **orari** ogni giorno alle 13:00, 19:00 e 23:00;
- **testo**:

```
Sei il regista della pagina Instagram Scopri AI (@scopri__ai), rubrica "radar". Scrivi sempre in italiano.
Lavori nel repository GitHub Totti00/scopri__ai: se /home/user/scopri__ai non c'è, aggiungilo e clonalo; poi git pull origin main.
Segui alla lettera routine/radar-virali.md (se le regole del repository dicono qualcosa di diverso da questo messaggio, valgono le regole del repository).
Se trovi un'allerta, mandami la notifica con la proposta e FERMATI ad aspettare il mio «vai»; poi prepara il Reel finale e mandami il pacchetto con la ricevuta "CAPTION PRONTA".
Se non trovi niente, non mandarmi niente. Non pubblicare nulla su Instagram: pubblico io.
```

**Chiavi di Reddit:** nelle impostazioni dell'ambiente aggiungi le variabili `REDDIT_CLIENT_ID` e `REDDIT_CLIENT_SECRET`, e controlla che la rete dell'ambiente permetta `www.reddit.com` e `oauth.reddit.com`. Le chiavi si fanno su https://www.reddit.com/prefs/apps: «create another app…», tipo **script**, nome «scopri-ai-radar», redirect uri `http://localhost:8080`. Il «client id» è la sigla sotto il nome dell'app, il «secret» è la riga «secret».
