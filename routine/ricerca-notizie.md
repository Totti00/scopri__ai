# Routine: ricerca notizie (ogni giorno, 07:45)

Il regista segue `routine/README.md`. Qui ci sono le indicazioni per questa rubrica (`news`). La sezione 1 la usa il `ricercatore`.

## 1. Cerca (notizie delle ultime 24–48 ore)
Nell'ordine:
0. **Elenco dal Mac delle 07:00** (`notizie/mac/AAAA-MM-GG-0700.md`, se c'è; `routine/radar-mac.md`): post di X di tutte le lingue delle ultime 12 ore con visualizzazioni, like e video, più Reddit e YouTube. Sono segnali: ogni voce si verifica come le altre (`strumenti/numeri-x.py` per i numeri e l'autore originale).
1. **Sale stampa ufficiali:** Google (blog.google e gemini.google/release-notes), OpenAI (openai.com/news/rss.xml), Anthropic (anthropic.com/news), Meta (about.fb.com/news), Apple (apple.com/newsroom), Microsoft, NVIDIA, Amazon, xAI, Mistral, DeepSeek.
2. **Newsletter:** TLDR AI e TLDR Tech di oggi e di ieri (`https://tldr.tech/ai/AAAA-MM-GG`, `https://tldr.tech/tech/AAAA-MM-GG`), The Rundown AI (`https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml`).
3. **Testate:** The Verge (rss AI), TechCrunch (feed AI), ANSA Tecnologia, Wired Italia, Repubblica Italian Tech (italian.tech e la pagina Instagram @it.italiantech), LaPresse (Tecnologia e LaSalute), AI News (ainews.it), Key4biz, Italia Informa, GIGAZINE, Google News in italiano (`https://news.google.com/rss/search?q=intelligenza+artificiale&hl=it&gl=IT&ceid=IT:it`).
4. **Reddit**: prima con l'API ufficiale, `python3 strumenti/reddit.py 24 300` (dal 15/12/2026; servono le chiavi del proprietario). Se dice «Reddit saltato», con `strumenti/leggi-pagina.cjs`: r/technology, r/artificial, r/OpenAI, r/ChatGPT, r/singularity, r/nottheonion (top del giorno). Per ogni post di X trovato, `python3 strumenti/numeri-x.py <link>` dà i numeri veri e il video.
5. **Hacker News**, ogni giorno (dal 10/12/2026): `python3 strumenti/hacker-news.py` dà le storie più votate delle ultime 48 ore, con punti e commenti. È un sito di programmatori: prendi solo ciò che può interessare o incuriosire una persona normale e annota i punti (es. «Hacker News, 870 punti»). Come Reddit, serve a trovare le notizie, non a confermarle.
6. Ricerca web per confermare e per completare.

## 2. Analisi e scelta
Le fanno l'`analista` e il `selezionatore` (vedi `.claude/agents/`), con queste regole:
- solo notizie di tech e AI che interessano o incuriosiscono una persona normale (`CLAUDE.md`, "Di cosa parliamo");
- tutto finisce in `notizie/AAAA-MM-GG.md`, anche le notizie con voto basso: servono per le news del lunedì;
- news lampo solo con voto **4 o 5**, al massimo una al giorno, cartella `carousels/AAAA-MM-GG-news-<argomento>/` (stile tweet o skill `scopri-carousel`: sceglie il proprietario);
- orari consigliati: carosello 12:30; Reel (solo se c'è un video bomba, `format/5-reel.md`) alle 20:00 dello stesso giorno.

## 3. Dopo la ricerca: aggiorna le parole del radar
Nei due blocchi «momento» di `strumenti/mac/ricerche.txt` (sotto `[x]` e sotto `[youtube]`) metti i modelli e i prodotti di cui si parla in questi giorni e togli quelli vecchi di più di una settimana. Per X **una sola riga** che li unisce con OR (es. `("GPT-6.3 Astra" OR Skydive) min_faves:1500 within_time:12h`): X limita il numero di ricerche. Il Mac le usa dal giro successivo.
