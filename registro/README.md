# Registro dei post e statistiche (dal 17/12/2026)

`post.csv` è l'elenco di tutti i post (una riga per cartella di `carousels/` e `archivio/`) con, accanto, come sono andati su Instagram. Serve a una cosa sola: capire **cosa funziona davvero**, invece di indovinarlo. Lo legge lo `statistico` (`.claude/agents/statistico.md`) ogni lunedì e le lezioni finiscono nella memoria del `selezionatore` (`.claude/agent-memory/selezionatore/MEMORY.md`).

## Chi scrive cosa
| Colonne | Chi le scrive | Quando |
|---|---|---|
| `data`, `cartella`, `rubrica`, `argomento`, `formato`, `stile`, `tipo`, `prima_riga` | `strumenti/statistiche.py registro` (le capisce dalla cartella) | ogni volta che gira |
| `voto`, `consiglio_seguito` | il regista alla consegna (Fase C di `routine/README.md`) con `statistiche.py segna`; per i post vecchi lo statistico, se è sicuro | a ogni post |
| `pubblicato_il`, `media_id`, `permalink`, `tipo_ig` e i numeri | `strumenti/statistiche.py api` (dal Mac) oppure `importa` (export CSV) | il lunedì |
| `note` | chiunque | quando serve |

I numeri: `copertura` (persone raggiunte), `visualizzazioni`, `mi_piace`, `commenti`, `salvataggi`, `condivisioni`, `interazioni`, `nuovi_follower` e `visite_profilo` (solo post), `durata_media_reel_ms` (solo Reel, in millisecondi). `letto_il` dice quando sono stati letti, `giorni_dopo` quanti giorni aveva il post in quel momento. Instagram li aggiorna con fino a 48 ore di ritardo: un post di ieri ha numeri ancora parziali.

## Da dove arrivano i numeri
1. **Dal Mac, in automatico** (il modo consigliato): il lunedì alle 7:15 `strumenti/mac/statistiche-mac.sh` legge i post degli ultimi 60 giorni con le API di Instagram, aggiorna `post.csv` e lo salva su GitHub. Alle 10:55 la routine «Scopri AI · Statistiche della settimana» li fa leggere allo statistico (`routine/statistiche-lunedi.md`).
2. **A mano, con un export**: da Meta Business Suite (o dal pannello professionale di Instagram) esporta i contenuti in CSV e mettilo in `registro/import/`. Lo statistico lo importa al giro dopo con `python3 strumenti/statistiche.py importa <file>` e scrive il nome in `registro/import/importati.txt`. Riconosce da solo le colonne in italiano e in inglese (copertura/reach, salvataggi/saves…).

## Il token di Instagram (una volta sola)
Le API di Instagram leggono le statistiche solo degli **account professionali** (creator o business). Il token **non va mai nel repository** (è pubblico) né in chat: resta nel Portachiavi del Mac.
1. Su developers.facebook.com crea un'app (tipo Business) e aggiungi il prodotto **Instagram** con l'**accesso tramite Instagram** (Instagram API with Instagram Login). Servono i permessi `instagram_business_basic` e `instagram_business_manage_insights`.
2. Nella configurazione dell'API aggiungi il tuo account @scopri__ai e genera il token dal pannello dell'app: quello del pannello è già "lungo" e dura 60 giorni.
3. Sul Mac, nel Terminale: `bash ~/Desktop/Claude/scopri__ai/strumenti/mac/token-instagram.sh` e incolla il token. Lo script lo prova e lo salva nel Portachiavi.
4. `bash ~/Desktop/Claude/scopri__ai/strumenti/mac/installa-statistiche.sh` (una volta). Poi prova subito: `bash ~/Desktop/Claude/scopri__ai/strumenti/mac/statistiche-mac.sh` → deve finire con «Salvato: registro/post.csv».

Il Mac **rinnova il token da solo** a ogni giro (dura altri 60 giorni ogni volta). Se il Mac resta spento più di 60 giorni il token scade: si rifà dal punto 2.
Diario: `~/Library/Logs/scopri-statistiche.log`.

## Comandi
```
python3 strumenti/statistiche.py registro            # aggiunge i post nuovi
python3 strumenti/statistiche.py api --giorni 60      # numeri dalle API (serve IG_ACCESS_TOKEN)
python3 strumenti/statistiche.py importa <file.csv>   # numeri da un export
python3 strumenti/statistiche.py riepilogo            # tabelle per lo statistico
python3 strumenti/statistiche.py segna <cartella> voto=4 "consiglio_seguito=in parte"   # voto e consiglio di un post
```

## Report
Ogni lunedì lo statistico scrive `registro/report/AAAA-MM-GG.md`: i numeri della settimana, i post migliori e peggiori, al massimo 3 lezioni. Le regole (`CLAUDE.md`, `brand/crescita.md`, `calendario.md`) non le cambia da solo: le propone al proprietario.
