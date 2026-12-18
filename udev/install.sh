#!/bin/sh
# Execute como usuário da sessão gráfica, na raiz do projeto.
set -eu
cd "$(dirname "$0")/.."
if [ "$(id -u)" = 0 ]; then
    echo "Execute como usuário comum. O script chama sudo somente quando necessário." >&2
    exit 1
fi
rule=udev/70-noru-lcd.rules
dest=/etc/udev/rules.d/70-noru-lcd.rules
port=$(.venv/bin/python - <<'PY'
from controller.device import matching_ports, select_device
import re
try:
    path = select_device(matching_ports())
except ValueError as exc:
    raise SystemExit(str(exc))
if not re.fullmatch(r"/dev/ttyACM[0-9]+", path):
    raise SystemExit(f"Porta inesperada: {path}")
print(path)
PY
)
udevadm verify "$rule"
if [ -e "$dest" ] && ! cmp -s "$rule" "$dest"; then
    echo "Já existe uma regra diferente em $dest. Confira o arquivo antes de continuar." >&2
    exit 1
fi
sudo install -m 0644 -o root -g root "$rule" "$dest"
sudo udevadm control --reload-rules
sudo udevadm trigger --action=add --settle "/sys/class/tty/${port##*/}"
if [ ! -r "$port" ] || [ ! -w "$port" ]; then
    echo "Regra instalada. Confira a sessão gráfica local e reinicie o computador se necessário." >&2
    exit 1
fi
echo "Acesso de leitura e escrita confirmado em $port."
