# Routine: statistiche del lunedì (dal 17/12/2026)

**Quando:** ogni lunedì alle 10:55 (ora italiana). Il Mac legge i numeri di Instagram alle 7:15 (`strumenti/mac/statistiche-mac.sh`) e li salva in `registro/post.csv`; questa routine li fa leggere allo `statistico`. Così il selezionatore impara da come sono andati davvero i post, e non solo dalle tue scelte.

Il regista lavora **senza fermate per il menu**: non prepara post.
1. Segue "Prima di tutto" di `routine/README.md` (repository, ora italiana, `CLAUDE.md`).
2. Fa lavorare lo `statistico` (`.claude/agents/statistico.md`).
3. Commit e push su `main` di `registro/`, `.claude/agent-memory/selezionatore/MEMORY.md` e degli eventuali file `notizie/` corretti.
4. **Notifica** con `PushNotification`, breve: la cosa più importante della settimana e i numeri chiave. Se i numeri non sono aggiornati, dillo e di' cosa fare (per esempio «rilancia strumenti/mac/token-instagram.sh sul Mac»), ma **una sola volta**: se anche la settimana prima il report diceva la stessa cosa, non mandare niente.
5. Se lo statistico propone di cambiare una regola, scrivila nella notifica con i numeri e 🛑 **fermati** ad aspettare il sì del proprietario. Con il sì aggiorna il file giusto (`CLAUDE.md`, `brand/crescita.md` o `calendario.md`), scrivi la data della decisione come negli altri punti, fai commit e push.

Mai pubblicare su Instagram, mai preparare post o menu in questa routine.
