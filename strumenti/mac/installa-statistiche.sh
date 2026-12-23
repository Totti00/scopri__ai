#!/bin/bash
# Installa le statistiche dal Mac (dal 17/12/2026): le fa partire da sole il lunedì alle 7:15 con launchd
# (il Mac si accende alle 6:55, vedi routine/radar-mac.md). La routine nel cloud le legge alle 10:55.
# Prima serve il token: bash strumenti/mac/token-instagram.sh
# Si lancia una volta sola:   bash ~/Desktop/Claude/scopri__ai/strumenti/mac/installa-statistiche.sh
# Per toglierle:              launchctl bootout gui/$(id -u)/it.scopriai.statistiche
set -e
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
NOME="it.scopriai.statistiche"
PLIST="$HOME/Library/LaunchAgents/$NOME.plist"
mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$NOME</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$REPO/strumenti/mac/statistiche-mac.sh</string></array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>SCOPRI_REPO</key><string>$REPO</string>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartCalendarInterval</key>
  <dict><key>Weekday</key><integer>1</integer><key>Hour</key><integer>7</integer><key>Minute</key><integer>15</integer></dict>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/scopri-statistiche.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/scopri-statistiche.log</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)/$NOME" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "✅ Statistiche dal Mac installate: partono il lunedì alle 7:15."
echo "   Il diario è in ~/Library/Logs/scopri-statistiche.log"
