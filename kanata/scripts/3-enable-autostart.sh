#!/bin/zsh
# Шаг 3: kanata в автозапуске через launchd (после того, как пробный запуск понравился).
# Запускать: sudo zsh kanata/scripts/3-enable-autostart.sh
# Выключить: sudo launchctl bootout system/local.kanata
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Запусти через sudo"; exit 1; }

REPO="${0:A:h:h}"
mkdir -p /Library/Logs/Kanata
install -o root -g wheel -m 644 "$REPO/launchd/local.kanata.plist" /Library/LaunchDaemons/
launchctl bootout system/local.kanata 2>/dev/null || true
launchctl bootstrap system /Library/LaunchDaemons/local.kanata.plist

echo "kanata запущена. Лог: /Library/Logs/Kanata/kanata.log"
echo "Добавь /usr/local/bin/kanata в System Settings → Privacy & Security: Input Monitoring и Device Control and Data Access"
