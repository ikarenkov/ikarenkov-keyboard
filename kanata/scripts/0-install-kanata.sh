#!/bin/zsh
# Шаг 0: kanata из Homebrew и симлинк конфига. Без sudo: zsh kanata/scripts/0-install-kanata.sh
set -euo pipefail

KANATA_DIR="${0:A:h:h}"
brew list kanata >/dev/null 2>&1 || brew install kanata

mkdir -p ~/.config/kanata
ln -sfn "$KANATA_DIR/kanata.kbd" ~/.config/kanata/kanata.kbd
kanata --check -c ~/.config/kanata/kanata.kbd
ls -l ~/.config/kanata/kanata.kbd
