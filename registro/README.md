# Registro dei post e statistiche (dal 17/12/2026)

`post.csv` è l'elenco di tutti i post (una riga per cartella di `carousels/` e `archivio/`) con, accanto, come sono andati su Instagram. Serve a una cosa sola: capire **cosa funziona davvero**, invece di indovinarlo. Lo legge lo `statistico` (`.claude/agents/statistico.md`) ogni lunedì e le lezioni finiscono nella memoria del `selezionatore` (`.claude/agent-memory/selezionatore/MEMORY.md`).

## Chi scrive cosa
| Colonne | Chi le scrive | Quando |
|---|---|---|
| `data`, `cartella`, `rubrica`, `argomento`, `formato`, `stile`, `tipo`, `prima_riga` | `strumenti/statistiche.py registro` (le capisce dalla cartella) | ogni volta che gira |
| `voto`, `consiglio_seguito` | il regista alla consegna (Fase C di `routine/README.md`) con `statistiche.py segna`; per i post vecchi lo statistico, se è sicuro | a ogni post |
| `pubblicato_il`, `ora`, `media_id`, `permalink`, `tipo_ig` e i numeri | `strumenti/statistiche.py api` (dal Mac) oppure `importa` (export CSV) | il lunedì |
| `lunghezza_reel_s` | `strumenti/statistiche.py registro`, dal video `reel.mp4` della cartella (o `reel-motion.mp4`) | ogni volta che gira |
| `note` | chiunque | quando serve |

I numeri: `copertura` (persone raggiunte), `visualizzazioni`, `mi_piace`, `commenti`, `salvataggi`, `condivisioni`, `interazioni`, `nuovi_follower` e `visite_profilo` (solo post), `durata_media_reel_ms` (solo Reel: quanto lo guardano in media, in millisecondi). `letto_il` dice quando sono stati letti, `giorni_dopo` quanti giorni aveva il post in quel momento. Instagram li aggiorna con fino a 48 ore di ritardo: un post di ieri ha numeri ancora parziali.

Dal 28/12/2026 anche:
- `ora`: l'ora di uscita, in ora italiana (dalle API; dall'export CSV solo se c'è il fuso orario). Serve a capire quali orari funzionano; il riepilogo li raggruppa in fasce (mattina, pomeriggio, sera, notte).
- `lunghezza_reel_s`: quanto dura il video del Reel, in secondi. Con `durata_media_reel_ms` dice **che parte del Reel la gente guarda** (tabella «quanto si guardano» del riepilogo). È la lunghezza del file nella cartella: se il proprietario lo taglia prima di pubblicarlo, il conto cambia.
- `registro/follower.csv`: i **follower della pagina**, una riga per lettura (`data`, `follower`, `post` pubblicati in tutto, `fonte`). La scrive `api` il lunedì; la prima riga (28/12/2026, 5 follower) l'ha detta il proprietario.

## Da dove arrivano i numeri
1. **Dal Mac, in automatico** (il modo consigliato): il lunedì alle 7:15 `strumenti/mac/statistiche-mac.sh` legge i post degli ultimi 60 giorni con le API di Instagram, aggiorna `post.csv` e lo salva su GitHub. Alle 10:55 la routine «Scopri AI · Statistiche della settimana» li fa leggere allo statistico (`routine/statistiche-lunedi.md`).
2. **A mano, con un export**: da Meta Business Suite (o dal pannello professionale di Instagram) esporta i contenuti in CSV e mettilo in `registro/import/`. Lo statistico lo importa al giro dopo con `python3 strumenti/statistiche.py importa <file>` e scrive il nome in `registro/import/importati.txt`. Riconosce da solo le colonne in italiano e in inglese (copertura/reach, salvataggi/saves…).

## Il token di Instagram (una volta sola)
Le API di Instagram leggono le statistiche solo degli **account professionali** (creator o business). Il token **non va mai nel repository** (è pubblico) né in chat: resta nel Portachiavi del Mac.

Dal 2026 le app nuove di Meta non possono più usare il «login con Instagram»: si usa l'**Unified login** (verificato il 21/12/2026, quando abbiamo creato l'app).
1. Su developers.facebook.com, entrando con il tuo profilo Facebook, registrati come sviluppatore e crea un'app con il caso d'uso **«Manage messaging & content on Instagram»** (nome senza «Instagram», per esempio «Scopri Statistiche»).
2. In **Casi d'uso → Personalizza → Autorizzazioni e funzioni** aggiungi `instagram_basic` e `instagram_manage_insights`.
3. In **«API setup with Unified login»** collega un **portfolio business** (gratis: nome «Scopri AI», il tuo nome e la tua email), poi crea la **configurazione** con `instagram_manage_insights` tra i permessi e la scadenza più lunga («mai», se c'è).
4. Sempre lì, in **«Generate access tokens»**: «Add account» invita @scopri__ai come «Instagram Tester»; l'invito si accetta su instagram.com dal computer (Impostazioni → Autorizzazioni dei siti web → App e siti web → Inviti tester). Poi «Generate token» e copia il token: lo mostra una volta sola. Non serve la revisione dell'app (App Review): è il tuo account e l'app resta in modalità sviluppo.
5. Sul Mac, nel Terminale: `bash ~/Desktop/Claude/scopri__ai/strumenti/mac/token-instagram.sh` e incolla il token. Lo script lo prova (`statistiche.py controlla`: account, post, permesso delle statistiche) e solo se va bene lo salva nel Portachiavi; il tipo di token lo scrive in `~/.config/scopri-statistiche.conf`.
6. `bash ~/Desktop/Claude/scopri__ai/strumenti/mac/installa-statistiche.sh` (una volta). Poi prova subito: `bash ~/Desktop/Claude/scopri__ai/strumenti/mac/statistiche-mac.sh` → deve finire con «Salvato: registro/post.csv».

**Scadenza:** il token dell'Unified login dura quanto dice la configurazione dell'app. Se scade, lo statistico lo segnala il lunedì («numeri non aggiornati»): si rigenera dal punto 4 e si rilancia il punto 5. I token vecchi del login con Instagram (graph.instagram.com) il Mac li rinnova da solo a ogni giro.
Diario: `~/Library/Logs/scopri-statistiche.log`.

## Comandi
```
python3 strumenti/statistiche.py registro            # aggiunge i post nuovi
python3 strumenti/statistiche.py api --giorni 60      # numeri dalle API (serve IG_ACCESS_TOKEN)
python3 strumenti/statistiche.py importa <file.csv>   # numeri da un export
python3 strumenti/statistiche.py riepilogo            # tabelle per lo statistico
python3 strumenti/statistiche.py controlla            # prova il token (serve IG_ACCESS_TOKEN)
python3 strumenti/statistiche.py segna <cartella> voto=4 "consiglio_seguito=in parte"   # voto e consiglio di un post
```

## Report
Ogni lunedì lo statistico scrive `registro/report/AAAA-MM-GG.md`: i numeri della settimana, i post migliori e peggiori, al massimo 3 lezioni. Le regole (`CLAUDE.md`, `brand/crescita.md`, `calendario.md`) non le cambia da solo: le propone al proprietario.
