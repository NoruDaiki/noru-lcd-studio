#!/usr/bin/env bash
set -euo pipefail
if (( EUID == 0 )); then
    echo 'Execute bash install.sh como usuário comum. O pacman solicitará sudo.' >&2
    exit 1
fi
cd -- "$(dirname -- "$0")"
command -v pacman >/dev/null || { echo 'Instalador para Arch Linux e CachyOS.' >&2; exit 1; }
rule=/etc/udev/rules.d/70-noru-lcd.rules
if [[ -e "$rule" ]] && ! cmp -s "$rule" udev/70-noru-lcd.rules; then
    echo "Aviso: $rule é diferente e tem prioridade. A regra local será preservada." >&2
fi
sudo pacman -S --needed base-devel git
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$work/controller" "$work/udev"
cp PKGBUILD LICENSE uninstall.sh studio.py noru_lcd.py "$work/"
cp controller/{__init__,device,instance,media,player,protocol,startup}.py "$work/controller/"
cp udev/70-noru-lcd.rules "$work/udev/"
cp -r packaging "$work/"
if [[ -d .git ]] && git diff --quiet HEAD -- .; then
    git rev-parse HEAD > "$work/REVISION"
fi
(
    cd "$work"
    makepkg --syncdeps --install --force
)
# Só migra o login de quem já havia ativado essa opção.
cd /usr/lib/noru-lcd-studio
/usr/bin/python -E -s -B - <<'PY'
from controller import startup
if startup.entry().is_file():
    startup.configure(True)
    print("Inicialização automática atualizada.")
PY
sudo udevadm control --reload-rules
for port in /sys/class/tty/ttyACM[0-9]*; do
    [[ -e "$port" ]] || continue
    usb=$(readlink -f "$port/device/..") || continue
    if [[ -r "$usb/idVendor" && -r "$usb/idProduct" ]] &&
       [[ $(<"$usb/idVendor") == 33c3 && $(<"$usb/idProduct") == 7792 ]]; then
        sudo udevadm trigger --action=add --settle "$port"
    fi
done
echo 'Instalação concluída. Abra Noru LCD Studio no menu de aplicativos.'
