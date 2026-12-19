#!/bin/bash
# Valida o conteúdo do pacote sem instalar nada no sistema.
set -eu
cd "$(dirname "$0")/.."
startdir=$PWD
pkgdir=$(mktemp -d)
trap 'rm -rf -- "$pkgdir"' EXIT
source ./PKGBUILD
package
desktop-file-validate "$pkgdir/usr/share/applications/$pkgname.desktop"
udevadm verify "$pkgdir/usr/lib/udev/rules.d/70-noru-lcd.rules"
for file in "$pkgdir"/usr/bin/*; do
    test -x "$file"
    bash -n "$file"
done
export QT_QPA_PLATFORM=offscreen XDG_CONFIG_HOME="$pkgdir/config"
cd "$pkgdir/usr/lib/$pkgname"
test -f icon.svg
python -B noru_lcd.py --version | grep -F "$pkgver"
python -B - <<'PY'
from PySide6.QtWidgets import QApplication
from studio import Studio
from controller import startup
from unittest.mock import patch
app = QApplication([])
window = Studio()
assert not window.windowIcon().pixmap(64, 64).isNull()
window.close()
with patch.object(startup, "__file__", "/usr/lib/noru-lcd-studio/controller/startup.py"):
    startup.configure(True)
    assert "Exec=/usr/bin/noru-lcd-studio --autostart" in startup.entry().read_text()
    startup.configure(False)
    assert not startup.entry().exists()
PY
