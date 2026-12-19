# Pacote local. Execute bash install.sh ou makepkg -si na raiz do projeto.
pkgname=noru-lcd-studio
pkgver=0.5.1
pkgrel=1
pkgdesc='Controle de mídia para telas USB HONGTAI no Linux'
arch=('any')
url='https://github.com/NoruDaiki/noru-lcd-studio'
license=('MIT')
depends=('python' 'python-pillow' 'python-pyserial' 'pyside6' 'qt6-svg' 'ffmpeg' 'systemd' 'git' 'bash')
makedepends=('desktop-file-utils')
options=('!debug')

check() {
    cd "$startdir"
    /usr/bin/desktop-file-validate packaging/noru-lcd-studio.desktop
    /usr/bin/udevadm verify udev/70-noru-lcd.rules
    /usr/bin/python -E -s -B -c 'from PySide6.QtWidgets import QApplication; import serial, PIL'
}

package() {
    cd "$startdir"
    local root="$pkgdir/usr" app="$pkgdir/usr/lib/$pkgname"
    install -dm755 "$app/controller"
    install -m644 studio.py noru_lcd.py "$app/"
    install -m644 controller/{__init__,device,instance,media,player,protocol,startup}.py "$app/controller/"
    install -Dm644 "packaging/$pkgname.svg" "$root/share/icons/hicolor/scalable/apps/$pkgname.svg"
    ln -s "../../share/icons/hicolor/scalable/apps/$pkgname.svg" "$app/icon.svg"
    install -Dm644 "packaging/$pkgname.desktop" "$root/share/applications/$pkgname.desktop"
    install -Dm644 udev/70-noru-lcd.rules "$root/lib/udev/rules.d/70-noru-lcd.rules"
    install -Dm644 LICENSE "$root/share/licenses/$pkgname/LICENSE"
    install -Dm755 packaging/launcher "$root/bin/$pkgname"
    install -Dm755 packaging/cli "$root/bin/noru-lcd"
    install -Dm755 packaging/update.sh "$root/bin/$pkgname-update"
    install -Dm755 uninstall.sh "$root/bin/$pkgname-uninstall"
    if [[ -s REVISION ]]; then
        install -m644 REVISION "$app/REVISION"
    fi
}
