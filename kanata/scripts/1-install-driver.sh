#!/bin/zsh
# Шаг 1: драйвер Karabiner-DriverKit-VirtualHIDDevice (версия, которую требует kanata)
# и его демон в автозапуске. Запускать: sudo zsh kanata/scripts/1-install-driver.sh
set -euo pipefail
[[ $EUID -eq 0 ]] || { echo "Запусти через sudo"; exit 1; }

# kanata 1.13 работает с драйвером 8.x (протокол 7), 6.x не подходит. 8.5.0 стоит и проверен на этом Маке.
DRIVER_VERSION="8.5.0"
KANATA_DIR="${0:A:h:h}"
TMP="$(mktemp -d)"
PKG="$TMP/Karabiner-DriverKit-VirtualHIDDevice-$DRIVER_VERSION.pkg"

curl -fsSL -o "$PKG" \
  "https://github.com/pqrs-org/Karabiner-DriverKit-VirtualHIDDevice/releases/download/v$DRIVER_VERSION/Karabiner-DriverKit-VirtualHIDDevice-$DRIVER_VERSION.pkg"
pkgutil --check-signature "$PKG" | grep -q "Developer ID Installer: Fumihiko Takayama" \
  || { echo "Подпись pkg не совпала, стоп"; exit 1; }

installer -pkg "$PKG" -target /
rm -rf "$TMP"
/Applications/.Karabiner-VirtualHIDDevice-Manager.app/Contents/MacOS/Karabiner-VirtualHIDDevice-Manager activate

install -o root -g wheel -m 644 "$KANATA_DIR/launchd/local.karabiner-vhiddaemon.plist" /Library/LaunchDaemons/
launchctl bootout system/local.karabiner-vhiddaemon 2>/dev/null || true
launchctl bootstrap system /Library/LaunchDaemons/local.karabiner-vhiddaemon.plist

echo
echo "Готово. Если macOS ждёт разрешения драйвера:"
echo "System Settings → General → Login Items & Extensions → Driver Extensions → включить .Karabiner-VirtualHIDDevice-Manager"
