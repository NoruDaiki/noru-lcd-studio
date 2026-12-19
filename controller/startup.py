"""Inicialização opcional da sessão gráfica Linux."""
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


def entry():
    root = os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(root) / "autostart" / "noru-lcd-studio.desktop"


def quoted(value):
    text = str(value)
    if any(c in text for c in "\r\n\t"):
        raise ValueError("Caminho incompatível com a inicialização automática.")
    for char in ('\\', '"', '$', '`'):
        text = text.replace(char, '\\' + char)
    return '"' + text.replace('\\', '\\\\').replace('%', '%%') + '"'


def configure(enabled):
    path = entry()
    if not enabled:
        path.unlink(missing_ok=True)
        return
    script = Path(__file__).resolve().parents[1] / 'studio.py'
    # Preserve o caminho do Python da venv, mesmo quando ele é um link.
    if script == Path("/usr/lib/noru-lcd-studio/studio.py"):
        command = "/usr/bin/noru-lcd-studio --autostart"
    else:
        command = f"{quoted(sys.executable)} {quoted(script)} --autostart"
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode='w', dir=path.parent, delete=False, encoding='utf8') as tmp:
        tmp.write("[Desktop Entry]\nType=Application\nName=Noru LCD Studio\n"
                  f"Exec={command}\nTerminal=false\n")
    Path(tmp.name).replace(path)
