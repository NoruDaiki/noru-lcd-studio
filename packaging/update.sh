#!/usr/bin/env bash
set -euo pipefail
if (( EUID == 0 )); then
    echo 'Execute a atualização como usuário comum.' >&2
    exit 1
fi
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
git clone --depth 1 --single-branch --branch stable \
    https://github.com/NoruDaiki/noru-lcd-studio.git "$work/repo"
cd "$work/repo"
current=/usr/lib/noru-lcd-studio/REVISION
if [[ -f "$current" && $(<"$current") == "$(git rev-parse HEAD)" ]]; then
    echo 'Noru LCD Studio já está atualizado.'
    exit 0
fi
git log -1 --format='%h %s'
read -r -p 'Feche o aplicativo. Instalar esta atualização? [s/N] ' answer
case "$answer" in
    s|S|sim|Sim) bash install.sh ;;
    *) echo 'Atualização cancelada.' ;;
esac
