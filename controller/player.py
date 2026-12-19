"""Transmissão contínua ou envio de um padrão de teste."""
import re
import time

from .media import frames
from .protocol import command, query, wrap_jpeg


def run(port, args, *, stop=None, on_frame=None, on_info=None, paused=None):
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
    stream = frames(args.file, w, h, args.fps, stop=stop,
                    rotation=getattr(args, "rotation", 0))
    jpeg = packet = pending = None
    last_sent = 0.0
    try:
        while not (stop and stop.is_set()):
            holding = paused is not None and paused.is_set() and packet is not None
            if holding:
                remaining = last_sent + 1 - time.monotonic()
                if remaining > 0:
                    (stop.wait if stop else time.sleep)(min(remaining, .04))
                    continue
            else:
                current = pending if pending is not None else next(stream, None)
                pending = None
                if current is None or (stop and stop.is_set()):
                    break
                if jpeg is not None and paused is not None and paused.is_set():
                    pending = current
                    continue
                if current is not jpeg:
                    packet = wrap_jpeg(current)
                if jpeg is None:
                    port.write(command(17))
                    print('Enviando padrão de teste.' if args.file is None else 'Reproduzindo em loop. Ctrl+C para parar.')
                jpeg = current
            last_sent = time.monotonic()
            for offset in range(0, len(packet), 20480):
                chunk = packet[offset:offset+20480]
                if port.write(chunk) != len(chunk):
                    raise IOError('Escrita serial incompleta.')
            if not holding and on_frame:
                on_frame(jpeg)
            if holding:
                continue
            delay = max(0, last_sent + 1/args.fps - time.monotonic())
            (stop.wait if stop else time.sleep)(delay)
    finally:
        stream.close()
