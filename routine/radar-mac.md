# Radar dal Mac: X, Reddit e YouTube con Agent-Reach (dal 15/12/2026)

Il Mac del proprietario legge X, Reddit e YouTube con **Agent-Reach** (https://github.com/Panniantong/Agent-Reach), usando i suoi login, e salva un elenco su GitHub **mezz'ora prima** delle routine nel cloud, che lo leggono:

| Ora | Mac (`strumenti/mac/radar-mac.sh`) | Cloud |
|---|---|---|
| 07:00 | elenco `notizie/mac/AAAA-MM-GG-0700.md` | 07:45 ricerca notizie (`ricerca-notizie.md`) |
| 12:30 · 18:30 · 22:30 | elenco | 13:07 · 19:07 · 23:07 radar (`radar-virali.md`) |

- X, Reddit e YouTube si leggono **in parallelo**; il salvataggio su GitHub è uno solo, alla fine (due salvataggi insieme si scontrano).
- Le ricerche sono in `strumenti/mac/ricerche.txt`: si cerca **in tutte le lingue**. Con il proprietario e nei post si scrive sempre in italiano (`CLAUDE.md`).
- I login (cookie) restano **solo sul Mac**: mai nell'ambiente cloud, mai in chat. Agent-Reach legge e basta: non scrive, non mette like.
- **Rischio:** X e Reddit vietano le letture automatiche; un account usato così può essere limitato. La guida di Agent-Reach consiglia un account secondario. Scelta del proprietario.
- **Reddit (prova del 15/12/2026):** risponde «blocked by network security» (403) anche dalla rete di casa e anche col login. Il programma prova una volta per giro e, se è bloccato, lo scrive e va avanti.

## Installazione (una volta)

Nel Terminale (Cmd+Spazio, «Terminale»), una riga alla volta.

### 1. Agent-Reach (fatto il 15/12/2026)
```
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip
agent-reach setup
agent-reach add twitter
agent-reach add reddit
agent-reach login twitter
```
Mai `pip install agent-reach`: secondo la documentazione è un altro progetto. Il login apre una finestra di Chrome apposta: si entra su X e poi si chiude.

### 2. Il repository: si usa quello che c'è già
Il proprietario ha già la sua copia in `~/Desktop/Claude/scopri__ai` (deciso il 15/12/2026: **una sola copia**, niente doppioni). Il radar non la tocca: lavora in una cartella temporanea presa dall'ultima versione su GitHub (`git worktree`), salva l'elenco e la cancella. Non cambia il ramo e non tocca le modifiche non salvate.
Serve solo che quella copia possa scaricare e caricare su GitHub (`git pull` e `git push` funzionano senza chiedere la password).

### 3. Prova a mano
```
cd ~/Desktop/Claude/scopri__ai
git pull
bash strumenti/mac/radar-mac.sh
```
Deve finire con «Salvato: notizie/mac/…md». Il file si vede anche su GitHub.

### 4. Il permesso per la Scrivania (una volta)
macOS non lascia entrare nella Scrivania i programmi che partono da soli. Visto che il repository sta lì:
Impostazioni di Sistema → **Privacy e sicurezza** → **Accesso completo al disco** → **+** → premi **Cmd+Maiusc+G**, scrivi `/bin/bash` → **Apri** → controlla che l'interruttore di «bash» sia acceso.
È un permesso largo (bash potrà leggere tutti i file): è il prezzo per tenere il repository sulla Scrivania. In alternativa si sposta la cartella fuori dalla Scrivania.

### 5. Orari automatici
```
bash ~/Desktop/Claude/scopri__ai/strumenti/mac/installa.sh
sudo pmset repeat wakeorpoweron MTWRFSU 06:55:00
```
La prima riga fa partire il radar alle 7:00, 12:30, 18:30 e 22:30. La seconda fa accendere il Mac da solo alle 6:55 (chiede la password del Mac; mentre la scrivi non si vede niente).

### 6. Il Mac non deve dormire
- Attaccato alla corrente e **con il coperchio aperto** (un MacBook chiuso dorme).
- Impostazioni di Sistema → **Batteria** → **Opzioni** → attiva «Impedisci lo stop automatico con l'alimentatore quando lo schermo è spento» (il nome può cambiare un po' con la versione di macOS).

## Se qualcosa non va
- **Diario:** `~/Library/Logs/scopri-radar.log` (si apre con `open ~/Library/Logs/scopri-radar.log`).
- **Login di X scaduto:** nell'elenco compare «⚠️ X … NEED_LOGIN» e il radar te lo dice. Si rifà `agent-reach login twitter`.
- **Agent-Reach da aggiornare:** `agent-reach update`, poi `agent-reach doctor --text` per controllare.
- **Fermare il radar dal Mac:** `launchctl bootout gui/$(id -u)/it.scopriai.radar`. Per riattivarlo si rilancia `installa.sh`.
- **«Operation not permitted» nel diario:** manca il permesso del passo 4.
