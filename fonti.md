# Fonti

Una notizia si pubblica solo se confermata da **almeno 2 fonti**, di cui almeno una di livello 1 o 2.
Le storie virali (post di X o Reddit) hanno regole a parte: vedi in fondo.

## Livello 1 — fonti ufficiali (la notizia nasce lì)
**Aziende AI e tech** (blog, sale stampa, account ufficiali su X):
- OpenAI, Anthropic, Google / Google DeepMind, Meta (anche WhatsApp e Instagram), Microsoft, Apple, Amazon, NVIDIA, xAI.
- Mistral AI, DeepSeek, Alibaba (Qwen), Perplexity, Samsung, Adobe, Spotify, Netflix, Tesla (quando parlano di tech).
- Repository ufficiali su GitHub, Hugging Face, paper su arXiv.

**Istituzioni:**
- Commissione e Parlamento europeo.
- Gazzetta Ufficiale, Governo.
- Garante Privacy, AgID, ACN, AGCOM, Banca d'Italia, Istat.

**Ricerca:** Nature, Science, NASA, ESA, CERN, INAF, CNR, siti delle università.

## Livello 2 — testate serie
**Internazionali:**
- Agenzie e giornali: Reuters, AP, Bloomberg, Financial Times, BBC, The Guardian, New York Times, CNBC, Axios.
- Tecnologia: The Verge, TechCrunch, Wired, Ars Technica, Engadget, The Information, MIT Technology Review, 404 Media.
- Prodotti Apple e Google: 9to5Mac, 9to5Google, MacRumors, Android Authority.

**Italiane:**
- Agenzie e giornali: ANSA (Tecnologia), LaPresse (anche la sezione LaSalute), Il Sole 24 Ore, Corriere (Innovazione e Tecnologia), Repubblica (Italian Tech, italian.tech), Il Post.
- Tecnologia: Wired Italia, DDay.it, HDblog, Tom's Hardware Italia, Punto Informatico, Agenda Digitale, StartupItalia.

## Livello 3 — segnali (servono a trovare le notizie, non a confermarle)
- **X:** ricercatori, giornalisti tech, utenti con post diventati virali.
- **Reddit:**
  - notizie: r/technology, r/artificial, r/Futurology;
  - prodotti AI: r/OpenAI, r/ChatGPT, r/ClaudeAI, r/GeminiAI, r/singularity, r/LocalLLaMA;
  - immagini e video AI: r/StableDiffusion, r/midjourney;
  - storie curiose: r/nottheonion, r/interestingasfuck;
  - Italia: r/italy, r/ItalyInformatica.
- **Hacker News** (news.ycombinator.com): da guardare ogni giorno con `strumenti/hacker-news.py` (dal 10/12/2026).
- **Altro:** Product Hunt, Google Trends.
- **Newsletter da controllare ogni giorno:** **TLDR** (edizioni AI e Tech, archivio su tldr.tech) e **The Rundown AI** (archivio su therundown.ai). Claude le legge online. Ogni notizia si segue fino al link originale e si conferma lì.
- **Altre newsletter:** Ben's Bites, Import AI.
- **Pagine internazionali:** @evolving.ai, @therundownai, @chatgptricks.
- **Pagine e siti italiani** (aggiunti il 23/10/2026): @it.italiantech (la pagina Instagram di Repubblica Italian Tech: la notizia si conferma sull'articolo o su una seconda testata), AI News (ainews.it), Key4biz, Italia Informa.
- **Altri siti internazionali:** GIGAZINE (gigazine.net, in inglese).

Una notizia vista solo qui **non si pubblica** finché non arriva una conferma di livello 1 o 2.

## Storie virali (post di X o Reddit)
A volte la notizia è il post stesso: per esempio l'utente che annulla l'ordine LEGO e Musk gli risponde. Si possono pubblicare a queste condizioni:
1. **Il post originale esiste ed è verificato:** link, account, data. Se girano solo screenshot, si cerca l'originale; se non si trova, non si pubblica.
2. **Seconda fonte:** almeno una testata di livello 1 o 2 ne ha parlato. In alternativa si racconta solo ciò che il post mostra ("un utente racconta che…"), mai come fatto accertato.
3. **"Virale" solo con i numeri:** like, visualizzazioni o commenti presi dal post.
4. **Lo screenshot del post si può usare:** è la fonte. L'account resta visibile; se è una persona comune, si oscurano foto profilo e cognome.
5. **Mai prendere in giro persone comuni.** Si racconta la storia, non si espone la persona.

## Cosa Claude riesce a leggere da qui
- **Siti, sale stampa e feed delle testate:** sì.
- **Reddit:** con l'API ufficiale, `strumenti/reddit.py` (dal 15/12/2026, con le chiavi dell'app Reddit del proprietario nell'ambiente). Senza chiavi, con il browser automatico, ma spesso chiede il login.
- **X:** no, chiede il login. I post di X si trovano tramite le testate che li citano, tramite Reddit (che spesso li riprende) oppure grazie al proprietario, che manda link o screenshot. Quando il link c'è, `strumenti/numeri-x.py` dà ora, visualizzazioni, like e video del post. Mai leggere X da siti che lo copiano (nitter e simili): aggira il login. Dal 15/12/2026 X (e Reddit, YouTube) si leggono anche dal Mac del proprietario con Agent-Reach e i suoi login: l'elenco arriva in `notizie/mac/` (`routine/radar-mac.md`).

## Curiosità senza scadenza (rubrica "Lo sapevi?")
- Riviste: Nature, Science, New Scientist, Scientific American, Quanta Magazine, Le Scienze, Focus.
- Enti: NASA, ESA, INAF, siti delle università.
- Treccani per le definizioni.
