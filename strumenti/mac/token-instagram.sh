#!/bin/bash
# Salva il token di Instagram nel Portachiavi del Mac (dal 17/12/2026, Unified login dal 21/12/2026).
# Si lancia la prima volta e quando il token va rifatto. Il token non va mai su GitHub né in chat.
# Come ottenerlo: registro/README.md, "Il token di Instagram".
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/token-instagram.sh
# Prima di salvarlo lo prova con  strumenti/statistiche.py controlla : quale account vede, se legge i post e
# se ha il permesso delle statistiche. Capisce da solo il tipo di token (Unified login delle app nuove,
# login con Instagram o con Facebook) e lo scrive in ~/.config/scopri-statistiche.conf (non è un segreto).
set -u
REPO="${SCOPRI_REPO:-$(cd "$(dirname "$0")/../.." && pwd)}"
SERVIZIO="scopri-ai-instagram"
CONF="$HOME/.config/scopri-statistiche.conf"
read -r -s -p "Incolla il token di Instagram (mentre lo incolli non si vede niente) e premi Invio: " TOKEN
echo
TOKEN=$(printf '%s' "$TOKEN" | tr -d '[:space:]')
[ -n "$TOKEN" ] || { echo "Nessun token: non ho salvato niente."; exit 1; }

if command -v python3 >/dev/null 2>&1; then PY=(python3); else PY=(uv run --no-project --quiet python); fi
echo "Provo il token con Meta…"
USCITA=$(IG_ACCESS_TOKEN="$TOKEN" "${PY[@]}" "$REPO/strumenti/statistiche.py" controlla)
ESITO=$?
printf '%s\n' "$USCITA" | grep -v '^HOST='
HOST=$(printf '%s\n' "$USCITA" | sed -n 's/^HOST=//p' | tail -1)

if [ "$ESITO" -ne 0 ]; then
  echo "❌ Non ho salvato il token: sistemalo come dice qui sopra e rilancia questo script."
  exit 1
fi
security add-generic-password -a "$USER" -s "$SERVIZIO" -w "$TOKEN" -U || { echo "Portachiavi non raggiungibile"; exit 1; }
mkdir -p "$(dirname "$CONF")"
printf 'IG_API_HOST=%s\n' "$HOST" > "$CONF"
echo "✅ Token salvato nel Portachiavi. Tipo: $HOST (scritto in $CONF)."
echo "   Prova adesso:  bash $REPO/strumenti/mac/statistiche-mac.sh"
