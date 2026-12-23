# TeamViewer: falla da 10 su 10, da aggiornare — STILE TWEET (FINALE del 10/12/2026)

_News lampo, menu 8, schema Problema → Soluzione, niente Reel. **Finale (seconda fermata, 10/12/2026):** il proprietario ha approvato la bozza, ha scelto la **copertina b** e gli hashtag con #intelligenzaartificiale al posto di #computer. Il resto è com'era nella bozza. File: `tweet.json` (copertina b + 4 slide interne + chiusura), `tweet-b.json` e `tweet-c.json` (solo copertina, dalla bozza). Resi con `python3 strumenti/tweet.py carousels/2026-12-10-news-teamviewer-falla/tweet.json` (versione finale; niente video, quindi solo PNG) in `exports/slide-01…06.png` e `exports/contact-sheet.jpg`. Le copertine alternative della bozza restano in `exports/copertina-b.png` (uguale a `slide-01.png`), `copertina-c.png` e `copertina-d.png`. Pacchetto: `publish.json` → `pubblicazione/`. Uscita: oggi alle 18:00 oppure domani venerdì 11/12 alle 12:30._

**In una frase:** per chi usa TeamViewer, anche solo per aiutare un parente: una falla da 10 su 10 permetteva di entrare nel computer via internet senza password. È già chiusa e non risultano attacchi, ma va aggiornato oggi alla 15.84.7. Invito: mandarlo a chi ti chiede aiuto col PC.

**Immagini:** tutte vere e a colori, intere nelle slide interne, senza scritte sotto. Sono screenshot nostri (Playwright, 10/12/2026) del bollettino TeamViewer TV-2026-1017 e dell'avviso ACN AL05/261207/CSIRT-ITA, copertina compresa (l'avviso ACN). L'immagine ufficiale dell'app presa dal sito TeamViewer (riquadro «Your ID / Password») resta solo nella copertina c, non scelta. Nessun video, nessuna immagine generata.

### 01 — Copertina (scelta: b)
- **Titolo (2 righe, maiuscolo):** UNA FALLA APRIVA / LA PORTA *DEL TUO PC* (accento lilla su «del tuo PC»). In `tweet.json` c'è lo stesso spazio indivisibile di `tweet-b.json` tra «la» e «porta», così va a capo come nella bozza.
- **Media:** `media/acn-avviso.png`, screenshot nostro dell'avviso ACN: logo dell'Agenzia per la cybersicurezza nazionale, «Rilevata vulnerabilità in TeamViewer», il codice AL05/261207/CSIRT-ITA e l'inizio della «Sintesi», che sfuma nel nero sotto il marchio.
- `slide-01.png` è identica, byte per byte, alla `copertina-b.png` della bozza.
- Nella bozza la copertina era la a (HAI TEAMVIEWER? / *AGGIORNALO* OGGI con `media/tv-app-primo-piano.png`): il render finale l'ha sostituita, resta nel commit della bozza (2551fb6).

### 02 — UNA FALLA DA 10 SU 10
- **Testo:** È il voto di gravità più alto. Chi la conosceva poteva entrare via internet nel computer con TeamViewer: *senza password* e senza che tu facessi niente.
- **Media:** `media/tv-bollettino-critico.png`, il bollettino TV-2026-1017 con il titolo «Critical Vulnerability Chain in TeamViewer Clients», «Priority ● Critical» e «CVSS 10.0 (Critical)», intero.

### 03 — NESSUN ATTACCO NOTO
- **Testo:** È stata segnalata tramite il programma che premia chi trova errori. Il 7 dicembre TeamViewer l'ha *chiusa* e non c'è segno che qualcuno l'abbia usata.
- **Media:** `media/tv-bollettino-sintesi.png`, il paragrafo «1. Summary» del bollettino («There is no indication that it has been exploited…»), intero.

### 04 — AGGIORNALO ALLA 15.84.7
- **Testo:** Vale per Windows, Mac e Linux: aprilo e installa l'aggiornamento, oppure scaricalo dal sito ufficiale. Sul telefono aggiorna l'app dallo store. Fallo anche sul PC di *mamma e papà*.
- **Media:** `media/acn-versioni.png`, la tabella dell'avviso ACN in italiano («Client Desktop / Piattaforma / Versione corretta», 15.84.7), intera.

### 05 — NON PUOI AGGIORNARE SUBITO?
- **Testo:** TeamViewer consiglia di chiuderlo del tutto finché non l'hai aggiornato. Il nostro consiglio: se non lo usi più, *disinstallalo*. Intanto, i PC non aggiornati accettano solo chi si era già collegato prima.
- **Media:** `media/tv-bollettino-soluzioni.png`, dal punto 4 del bollettino: «If an immediate update is not possible, we recommend stopping the TeamViewer applications and services…» e «We recommend enabling automatic updates…», intero.

### 06 — Chiusura
- **Profilo grande:** foto profilo, «Scopri AI», «@scopri__ai»
- **Titolo:** CHI TI CHIAMA / QUANDO *IL PC* NON VA? (accento lilla su «il PC»)
- **Pulsante:** 📩 Mandalo a chi ti chiede aiuto col PC (sta su una riga, niente testo sotto)
- **In fondo:** 🔔 Seguici per non perdere le prossime notizie

### Copertine alternative (dalla bozza)
- **copertina-b** (`tweet-b.json`): UNA FALLA APRIVA / LA PORTA *DEL TUO PC* (titolo b del menu), con l'avviso ACN (`media/acn-avviso.png`). **Scelta dal proprietario:** ora è `slide-01.png`.
- **copertina-c** (`tweet-c.json`): IL PROGRAMMA CHE USI / PER AIUTARE *MAMMA* / VA AGGIORNATO, con l'immagine dell'app (`media/tv-app-primo-piano.png`). Non scelta. (Nella bozza avevo aggiunto «va aggiornato» al titolo c del menu, perché nel tweet non c'è la riga piccola sopra.)
- **copertina-d**: HAI TEAMVIEWER? / *AGGIORNALO* OGGI con l'avviso ACN. Non scelta.

### Caption (stile tweet: 788 caratteri, prima riga di 114, 5 hashtag)
È il testo della bozza parola per parola; cambiano solo gli hashtag. Controllata da `publish-pack.py` con `"stile": "tweet"`, `"tipo": "notizia"` e `"parole": ["teamviewer", "falla", "aggiorna"]`: ✅ CAPTION PRONTA.

> ⚠️💻 TeamViewer, falla da 10 su 10: se lo usi per dare o ricevere aiuto col computer, aggiornalo oggi alla 15.84.7.
>
> Non risultano attacchi, ma i dettagli tecnici usciranno più avanti. E, avverte TeamViewer, tra un aggiornamento e i primi attacchi ai PC non aggiornati passa sempre meno tempo.
>
> Di serie TeamViewer cerca gli aggiornamenti una volta a settimana: non aspettare, controlla tu. Su Windows 7 e 8 serve la 15.64.12.
>
> Se aiuti un parente, puoi aggiornare anche il suo TeamViewer a distanza: durante il collegamento c'è un pulsante apposta.
>
> Tu cosa ne pensi? 🤔💬
>
> Fonti: TeamViewer (bollettino TV-2026-1017 e guida all'aggiornamento), ACN – CSIRT Italia
>
> 📩 Mandalo a chi ti chiede aiuto col PC
>
> #teamviewer #sicurezzainformatica #cybersecurity #tecnologia #intelligenzaartificiale

**Hashtag (scelti dal proprietario il 10/12/2026):** quelli della regola di sempre (`brand/crescita.md`: #intelligenzaartificiale + prodotto + tema), `#teamviewer #sicurezzainformatica #cybersecurity #tecnologia #intelligenzaartificiale`. Tolto `#computer`, che nella bozza era la prima proposta perché la notizia non ha AI dentro.

**Riga «Fonti»:** il regista l'aveva indicata come «Fonti: TeamViewer (bollettino TV-2026-1017), ACN – CSIRT Italia». Ho aggiunto «e guida all'aggiornamento» perché due informazioni della caption non vengono dal bollettino: il controllo settimanale degli aggiornamenti e l'aggiornamento a distanza.

### Hook alternativi (dal menu)
- a) HAI TEAMVIEWER? / *AGGIORNALO* OGGI: scelto nel menu, sostituito dalla b alla seconda fermata; con l'avviso ACN è in `copertina-d.png`
- b) UNA FALLA APRIVA / LA PORTA *DEL TUO PC*: **scelto**, in `slide-01.png` (uguale a `copertina-b.png`)
- c) IL PROGRAMMA CHE USI / PER AIUTARE *MAMMA* (+ «va aggiornato»): in `copertina-c.png`

### Note sui contenuti
- Mai «hackerato», «attacco hacker» o «violato»: è una falla trovata e già corretta. Tutto al passato («poteva»).
- «10 su 10»: è il punteggio CVSS 3.1 di 10.0, il massimo («Critical»). Il vettore è CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H, cioè via rete (internet compresa), senza credenziali (da qui «senza password») e senza nessuna azione dell'utente. ACN: «attaccante remoto non autenticato».
- «Entrare nel computer» semplifica «execute code on affected devices over a network», cioè far girare programmi sul computer da lontano.
- «Il 7 dicembre l'ha chiusa»: è la data del bollettino e dell'avviso ACN, con le versioni corrette già disponibili.
- «Nessun attacco noto» viene da «There is no indication that it has been exploited». La falla non era nota prima del bollettino, e i dettagli tecnici usciranno quando la gente avrà aggiornato. È stata segnalata tramite il bug bounty (il programma che premia chi trova errori); chi l'ha trovata non è nominato.
- Versioni sicure: 15.84.7 per Full Client, Host e QuickSupport (Windows, macOS, Linux), per Portable e per Windows ARM; 15.64.12 per Windows 7 e 8; QuickSupport 15.84.325 su Android e 15.84.419 su iOS; Host 15.84.326 su Android. I rami vecchi 14.7.48883 e 13.2.x restano solo qui. DEX, Frontline ed Engage non sono colpiti: sono prodotti per aziende, lasciati fuori.
- Come si aggiorna: nelle slide resto generico («aprilo e installa l'aggiornamento, oppure scaricalo dal sito ufficiale»). Ho letto la guida ufficiale «Update TeamViewer» (ultima modifica 21/05/2026). Dice tre cose:
  - l'aggiornamento automatico di serie controlla una volta a settimana (in caption);
  - a mano, nell'interfaccia nuova, si va in basso a sinistra su Help e poi Check for new version. Le etichette italiane non le ho verificate, quindi non le scrivo;
  - a distanza, durante il collegamento, c'è il pulsante Remote update nella barra della sessione (in caption, senza il nome del pulsante).
- «Chiuderlo del tutto»: TeamViewer scrive «stopping the TeamViewer applications and services», quindi anche il servizio, non solo la finestra.
- «Se non lo usi più, disinstallalo» è un consiglio nostro, non del bollettino: sulla slide c'è scritto «Il nostro consiglio».
- La protezione temporanea: i dispositivi non aggiornati accettano collegamenti solo dai partner che si erano già collegati prima; per quelli nuovi serve l'aggiornamento. TeamViewer: «does not replace the security update».
- Nella storia non c'è AI, ed è giusto così.
- Immagini scartate:
  - le immagini promozionali della pagina prodotto TeamViewer (foto di stock; in una compare «Copilot», un'AI che qui non c'entra);
  - la pagina italiana di download come copertina (più piatta, e con il logo tagliato).
- Su Wikimedia Commons ci sono anche la schermata ufficiale di TeamViewer Remote 15 in italiano (pubblicata da TeamViewer, CC BY-SA 4.0) e le foto della sede di Göppingen. Non le ho usate perché Wikimedia blocca gli scaricamenti automatici; se le vuoi, si scaricano a mano.

### Testi alternativi (finali: `publish.json` e `pubblicazione/02-testi-alternativi.txt`)
1. Avviso dell'Agenzia per la cybersicurezza nazionale su TeamViewer; sotto, il titolo «Una falla apriva la porta del tuo PC».
2. Bollettino di sicurezza TeamViewer TV-2026-1017: falla critica nei client, gravità CVSS 10.0, il massimo.
3. Sintesi del bollettino TeamViewer: nessun segno che la falla sia stata sfruttata, versioni corrette disponibili.
4. Tabella dell'Agenzia per la cybersicurezza nazionale: TeamViewer va aggiornato alla versione 15.84.7.
5. Bollettino TeamViewer: se non puoi aggiornare subito, ferma TeamViewer e attiva gli aggiornamenti automatici.
6. Chiusura di Scopri AI: «Chi ti chiama quando il PC non va?» e il pulsante «Mandalo a chi ti chiede aiuto col PC».

### Fonti (consultate il 10/12/2026)
- [TeamViewer, bollettino TV-2026-1017, 07/12/2026](https://www.teamviewer.com/en/resources/trust-center/security-bulletins/tv-2026-1017/), letto per intero
- [ACN / CSIRT Italia, AL05/261207/CSIRT-ITA, 07/12/2026 ore 16:37](https://www.acn.gov.it/portale/w/rilevata-vulnerabilita-in-teamviewer), letto per intero
- Bollettino e avviso ACN ricontrollati per il finale (10/12, ore 12:45): invariati, ultimo aggiornamento il 7/12, nessuno sfruttamento noto.
- [TeamViewer, guida «Update TeamViewer», ultima modifica 21/05/2026](https://www.teamviewer.com/it/global/support/knowledge-base/teamviewer-remote/update/update-teamviewer/)
- Immagine dell'app (solo nella copertina c, non scelta): sito ufficiale TeamViewer, [pagina italiana di download](https://www.teamviewer.com/it/download/windows/), file `product-teamviewer-remote-support-banner.webp`
- A conferma, dal menu (non rilette oggi): Tom's Hardware Italia, Malwarebytes, Help Net Security, TurboLab
