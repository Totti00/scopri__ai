#!/bin/bash
# Salva il token di Instagram nel Portachiavi del Mac (dal 17/12/2026). Si lancia la prima volta e quando il token
# va rifatto (se il Mac non lo rinnova per 60 giorni scade). Il token non va mai su GitHub né in chat.
# Come ottenerlo: registro/README.md, "Il token di Instagram".
#     bash ~/Desktop/Claude/scopri__ai/strumenti/mac/token-instagram.sh
set -u
SERVIZIO="scopri-ai-instagram"
read -r -s -p "Incolla il token di Instagram (mentre lo incolli non si vede niente) e premi Invio: " TOKEN
echo
[ -n "$TOKEN" ] || { echo "Nessun token: non ho salvato niente."; exit 1; }

RISPOSTA=$(printf '%s' "$TOKEN" | curl -s --max-time 30 -G \
             --data-urlencode "fields=user_id,username" --data-urlencode "access_token@-" \
             https://graph.instagram.com/v25.0/me)
NOME=$(printf '%s' "$RISPOSTA" | python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("username",""))
except Exception: print("")')
if [ -z "$NOME" ]; then
  echo "Instagram non accetta questo token: $RISPOSTA"
  echo "Controlla di aver copiato tutto il token e che l'app abbia i permessi instagram_business_basic e instagram_business_manage_insights."
  exit 1
fi
security add-generic-password -a "$USER" -s "$SERVIZIO" -w "$TOKEN" -U
echo "✅ Token salvato nel Portachiavi per l'account @$NOME."
echo "   Prova adesso:  bash $(cd "$(dirname "$0")" && pwd)/statistiche-mac.sh"
