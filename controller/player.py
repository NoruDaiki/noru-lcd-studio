"""Transmissão contínua ou envio de um padrão de teste."""
import re
import time

from .media import frames
from .protocol import command, query, wrap_jpeg


def run(port, args, *, stop=None, on_frame=None, on_info=None):
    data = query(port)
    w, h = data.get('width'), data.get('height')
    version = str(data.get('version', '?'))
    print(f"Modelo: {data.get('model','?')} | Resolução: {w}×{h} | Firmware: {version}")
    if on_info:
        on_info(data)
    if args.action == 'info' or (stop and stop.is_set()):
        return
    if not all(type(n) is int and 1 <= n <= 4096 for n in (w,h)):
        raise ValueError('Resolução inválida. Reprodução cancelada.')
    match = re.fullmatch(r'(\d+)\.(\d+)(?:\.\d+)*', version)
    if not match or tuple(map(int, match.groups())) <= (2,8):
        raise ValueError('Esta versão requer firmware identificado acima de 2.8.')
    stream = frames(args.file, w, h, args.fps, stop=stop)
    try:
        for i, jpeg in enumerate(stream):
            if stop and stop.is_set():
                break
            packet = wrap_jpeg(jpeg)
            if i == 0:
                port.write(command(17))
                print('Enviando padrão de teste.' if args.file is None else 'Reproduzindo em loop. Ctrl+C para parar.')
            start = time.monotonic()
            for offset in range(0,len(packet),20480):
                chunk = packet[offset:offset+20480]
                if port.write(chunk) != len(chunk):
                    raise IOError('Escrita serial incompleta.')
            if on_frame:
                on_frame(jpeg)
            delay = max(0, start + 1/args.fps - time.monotonic())
            if stop is None:
                time.sleep(delay)
            elif stop.wait(delay):
                break
    finally:
        stream.close()
