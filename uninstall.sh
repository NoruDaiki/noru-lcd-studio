#!/usr/bin/env bash
set -euo pipefail
if (( EUID == 0 )); then
    echo 'Execute a desinstalação como usuário comum.' >&2
    exit 1
fi
echo 'Feche o Noru LCD Studio antes de continuar. Suas mídias e preferências serão preservadas.'
entry="${XDG_CONFIG_HOME:-$HOME/.config}/autostart/noru-lcd-studio.desktop"
sudo pacman -R noru-lcd-studio
if [[ -f "$entry" ]] && grep -Fxq 'Exec=/usr/bin/noru-lcd-studio --autostart' "$entry"; then
    rm -- "$entry"
fi
sudo udevadm control --reload-rules
echo 'Aplicativo removido. Regras locais em /etc/udev foram mantidas.'
