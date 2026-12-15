#!/bin/bash
# Installa il radar dal Mac (dal 15/12/2026): lo fa partire da solo alle 7:00, 12:30, 18:30 e 22:30 con launchd.
# Si lancia una volta sola:   bash ~/Desktop/Claude/scopri__ai/strumenti/mac/installa.sh
# Per toglierlo:              launchctl bootout gui/$(id -u)/it.scopriai.radar
set -e
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
NOME="it.scopriai.radar"
PLIST="$HOME/Library/LaunchAgents/$NOME.plist"
mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"

orario() { printf '    <dict><key>Hour</key><integer>%s</integer><key>Minute</key><integer>%s</integer></dict>\n' "$1" "$2"; }

cat > "$PLIST" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$NOME</string>
  <key>ProgramArguments</key>
  <array><string>/bin/bash</string><string>$REPO/strumenti/mac/radar-mac.sh</string></array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>SCOPRI_REPO</key><string>$REPO</string>
    <key>PATH</key><string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
  </dict>
  <key>StartCalendarInterval</key>
  <array>
$(orario 7 0)
$(orario 12 30)
$(orario 18 30)
$(orario 22 30)
  </array>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/scopri-radar.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/scopri-radar.log</string>
</dict>
</plist>
EOF

launchctl bootout "gui/$(id -u)/$NOME" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "✅ Radar dal Mac installato: parte alle 7:00, 12:30, 18:30 e 22:30."
echo "   Il diario è in ~/Library/Logs/scopri-radar.log"
echo
echo "Ultimo passo: fai accendere il Mac da solo alle 6:55 (ti chiede la password del Mac):"
echo "   sudo pmset repeat wakeorpoweron MTWRFSU 06:55:00"
