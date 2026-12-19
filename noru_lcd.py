"""Noru LCD Studio • controlador HONGTAI para Linux."""
import argparse
from pathlib import Path
import sys
import time

from controller.device import open_panel
from controller.player import run
from controller.protocol import query  # Compatibilidade com a API de diagnóstico v0.1.


def main():
    parser = argparse.ArgumentParser(description='Noru LCD • HONGTAI')
    parser.add_argument("--version", action="version", version="Noru LCD Studio 0.5.0")
    parser.set_defaults(file=None, fps=10)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('info')
    commands.add_parser('test')
    play = commands.add_parser('play')
    play.add_argument('file', type=Path)
    play.add_argument('--fps', type=int, default=10, choices=range(1,31))
    play.add_argument('--rotate', dest='rotation', type=int, default=0,
                      choices=(0, 90, 180, 270), help='Rotação em graus no sentido horário')
    args = parser.parse_args()
    if args.file is not None and not args.file.is_file():
        raise ValueError(f"Arquivo não encontrado: {args.file}")
    with open_panel() as port:
        time.sleep(.25)
        run(port, args)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nEncerrado.')
    except (OSError, ValueError, ImportError) as exc:
        sys.exit(f'Erro: {exc}')
