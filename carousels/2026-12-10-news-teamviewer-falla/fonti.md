# Fonti — TeamViewer, falla da 10 su 10 (news lampo, 10/12/2026)

Consultate il **10/12/2026**. Ricerca e menu sono in `notizie/2026-12-10.md` (voce 8, aggiunta alle 12:00 su richiesta del proprietario). Il bollettino TeamViewer e l'avviso ACN li ho letti per intero per la bozza e ricontrollati per il finale alle 12:45: sono invariati, l'ultimo aggiornamento è del 7/12 e non c'è nessuno sfruttamento noto.

In caption: «Fonti: TeamViewer (bollettino TV-2026-1017 e guida all'aggiornamento), ACN – CSIRT Italia».

## Le due fonti della notizia (regola 1, entrambe di livello 1)
- **TeamViewer**, bollettino di sicurezza **TV-2026-1017**, «Critical Vulnerability Chain in TeamViewer Clients», pubblicato il 07/12/2026 e aggiornato l'ultima volta lo stesso giorno: https://www.teamviewer.com/en/resources/trust-center/security-bulletins/tv-2026-1017/
  - Priorità «Critical», CVSS 10.0, vettore CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H, CVE-2026-125690.
  - «At the time of publication, there is no indication that the vulnerability chain has been exploited.»
  - Versioni corrette, la misura temporanea (collegamenti solo dai partner già noti) e i consigli se non si può aggiornare subito.
- **ACN / CSIRT Italia**, avviso **AL05/261207/CSIRT-ITA**, «Rilevata vulnerabilità in TeamViewer», 07/12/2026 ore 16:37 (versione 1.0, nessun aggiornamento): https://www.acn.gov.it/portale/w/rilevata-vulnerabilita-in-teamviewer
  - Gravità «critica», «attaccante remoto non autenticato».
  - Nella tabella CVE non ci sono né PoC né sfruttamento; c'è la tabella delle versioni corrette (15.84.7 e le altre).

## Altra fonte ufficiale (solo per la caption)
- **TeamViewer**, guida «Update TeamViewer», ultima modifica 21/05/2026: https://www.teamviewer.com/it/global/support/knowledge-base/teamviewer-remote/update/update-teamviewer/
  - Da qui vengono due cose della caption: l'aggiornamento automatico di serie controlla una volta a settimana, e durante il collegamento c'è un pulsante (Remote update) per aggiornare TeamViewer a distanza.

## A conferma (dal menu, non rilette oggi)
- Tom's Hardware Italia: https://www.tomshw.it/hardware/falle-critiche-in-teamviewer-perche-aggiornare-subito. L'ho vista solo nei risultati di ricerca: la pagina risponde 403.
- Malwarebytes, Help Net Security (08/12), Neowin, TurboLab (aggiornato il 09/12): citate nella ricerca del mattino, senza link.

## Immagini (chi le ha fatte)
Nessun video, nessuna immagine generata, nessun fotomontaggio.

| Slide | File | Autore / origine | Note |
|---|---|---|---|
| 1 (copertina b) | `media/acn-avviso.png` | **Screenshot nostro** (Playwright, 10/12/2026) dell'avviso ACN AL05/261207/CSIRT-ITA, pagina qui sopra | 1400×1166. Si vedono il logo dell'Agenzia per la cybersicurezza nazionale, il titolo «Rilevata vulnerabilità in TeamViewer» e l'inizio della «Sintesi» |
| 2 | `media/tv-bollettino-critico.png` | **Screenshot nostro** (Playwright, 10/12/2026) del bollettino TeamViewer TV-2026-1017 | 2280×1290: titolo, «Priority ● Critical», «CVSS 10.0 (Critical)», CVE |
| 3 | `media/tv-bollettino-sintesi.png` | **Screenshot nostro** dello stesso bollettino, paragrafo «1. Summary» | 1290×639 |
| 4 | `media/acn-versioni.png` | **Screenshot nostro** dell'avviso ACN, tabella «Client Desktop / Piattaforma / Versione corretta» | 1400×700 |
| 5 | `media/tv-bollettino-soluzioni.png` | **Screenshot nostro** del bollettino TeamViewer, punto 4 (se non puoi aggiornare subito, aggiornamenti automatici) | 1680×792 |
| 6 (chiusura) | `brand/logo/ufficiale/foto-profilo.png` | Scopri AI | |

**Non usata nel post pubblicato:** `media/tv-app-primo-piano.png` (1080×900). È l'immagine ufficiale di TeamViewer Remote presa dal sito TeamViewer: file `product-teamviewer-remote-support-banner.webp` della [pagina italiana di download](https://www.teamviewer.com/it/download/windows/), ritagliata sul riquadro «Your ID / Password». Era nella copertina a della bozza e resta solo in `exports/copertina-c.png`, che non è stata scelta.

Scartate nella bozza: le immagini promozionali della pagina prodotto TeamViewer (foto di stock; in una compare Copilot, che qui non c'entra) e la pagina italiana di download intera come immagine di copertina (più piatta e con il logo tagliato).
