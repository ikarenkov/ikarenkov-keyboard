#!/bin/zsh
# Шаг 0: kanata с GitHub в /usr/local/bin и симлинк конфига.
# Запускать без sudo: zsh kanata/scripts/0-install-kanata.sh (пароль спросит на установке бинарника).
#
# Не Homebrew: там пока только 1.12, а она не работает с драйвером 8.x (протокол 5 против 7).
# Поддержка драйвера v8 появилась в 1.13 (PR jtroo/kanata#2123). Выйдет стабильная 1.13 в brew —
# можно вернуться на brew и поправить путь в launchd/local.kanata.plist.
set -euo pipefail

KANATA_VERSION="v1.13.0-prerelease-1"
KANATA_DIR="${0:A:h:h}"
TMP="$(mktemp -d)"

gh release download "$KANATA_VERSION" -R jtroo/kanata -p 'macos-binaries-arm64.zip' -D "$TMP"
unzip -q "$TMP/macos-binaries-arm64.zip" -d "$TMP"
sudo install -o root -g wheel -m 755 "$TMP/kanata_macos_arm64" /usr/local/bin/kanata
rm -rf "$TMP"

# brew-версия стоит в PATH раньше /usr/local/bin и перекрыла бы новую
if brew list kanata >/dev/null 2>&1; then brew uninstall kanata; fi

mkdir -p ~/.config/kanata
ln -sfn "$KANATA_DIR/kanata.kbd" ~/.config/kanata/kanata.kbd
/usr/local/bin/kanata --version
/usr/local/bin/kanata --check -c ~/.config/kanata/kanata.kbd
