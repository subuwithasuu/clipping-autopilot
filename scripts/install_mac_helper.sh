#!/usr/bin/env bash
# Installs the clipping Mac helper as a login agent (runs at login, then hourly). Undo with:
#   launchctl bootout gui/$(id -u)/com.scalemindsetdaily.cliphelper
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
LABEL=com.scalemindsetdaily.cliphelper
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
mkdir -p "$HOME/Library/LaunchAgents" "$HOME/Library/Logs"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array>
    <string>$REPO/.venv/bin/python</string><string>$REPO/scripts/mac_helper.py</string>
  </array>
  <key>WorkingDirectory</key><string>$REPO</string>
  <key>RunAtLoad</key><true/>
  <key>StartInterval</key><integer>1800</integer>
  <key>StartCalendarInterval</key><array>      <!-- 16:30 / 16:45 IST (Mac clock is IST): lid opened at 16:30 -> helper starts within seconds; the lock stops overlap -->
    <dict><key>Hour</key><integer>16</integer><key>Minute</key><integer>30</integer></dict>
    <dict><key>Hour</key><integer>16</integer><key>Minute</key><integer>45</integer></dict>
  </array>
  <key>EnvironmentVariables</key><dict>
    <key>PATH</key><string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin:$HOME/.local/bin</string>
  </dict>
  <key>StandardOutPath</key><string>$HOME/Library/Logs/clipping-helper.log</string>
  <key>StandardErrorPath</key><string>$HOME/Library/Logs/clipping-helper.log</string>
</dict></plist>
PL
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "installed $LABEL (log: ~/Library/Logs/clipping-helper.log)"
