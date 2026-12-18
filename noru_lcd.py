"""Noru LCD • CachyOS / HONGTAI 33c3:7792. Requer pyserial, Pillow e FFmpeg.
Protocolo: https://github.com/dinoyoshi/serial-lcd-panel-client/blob/main/docs/PROTOCOL.md
"""
import argparse
import io
import json
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
from PIL import Image, ImageDraw


def checksum(data):
    return struct.pack('<H', sum(data) & 65535)


def command(key):
    header = bytes([0x55, 0xaa, 7, 0, key])
    return header + checksum(header)


def query(port):
    port.reset_input_buffer()
    port.write(command(6))
    deadline = time.monotonic() + 3

    def read(n):
        buf = bytearray()
        while len(buf) < n:
            if time.monotonic() >= deadline:
                raise ValueError(f'Sem resposta completa em 3 s ({len(buf)}/{n} bytes).')
            buf.extend(port.read(n - len(buf)))
        return bytes(buf)

    magic = read(2)
    while magic != b'\x55\xaa':
        magic = magic[1:] + read(1)
    header = magic + read(3)
    size = int.from_bytes(header[2:4], 'little')
    if not 7 <= size <= 16384 or header[4] != 6:
        raise ValueError('Cabeçalho inesperado: ' + header.hex(' '))
    body = read(size - 7)
    if read(2) != checksum(header + body):
        raise ValueError('Checksum inválido na resposta.')
    if len(body) <= 1:
        raise ValueError('Status do painel: ' + body.hex())
    obj = json.loads(body.rstrip(b'\x00'))
    if not isinstance(obj, dict) or not isinstance(obj.get('data', obj), dict):
        raise ValueError('Resposta sem dados do painel.')
    return obj.get('data', obj)


def encode(image):
    out = io.BytesIO()
    image.save(out, 'JPEG', quality=80, subsampling=2)
    jpeg = out.getvalue()
    packet = struct.pack('<I', len(jpeg)) + jpeg
    return packet + checksum(packet)


def frames(path, w, h, fps):
    if path is None:
        img = Image.new('RGB', (w, h), '#101424')
        draw = ImageDraw.Draw(img)
        for i, color in enumerate(['#985aff', '#16dabc', '#ffb348']):
            draw.rectangle((i*w//3, h//3, (i+1)*w//3-1, 2*h//3), fill=color)
        draw.polygon([(w//2,h//10),(w*2//5,h//4),(w*3//5,h//4)], fill='white')
        yield encode(img)
        return
    if not path.is_file():
        raise ValueError(f'Arquivo não encontrado: {path}')
    vf = (f'fps={fps}:round=up,scale={w}:{h}:force_original_aspect_ratio=decrease,'
          f'pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1')
    args = ['ffmpeg','-nostdin','-loglevel','error','-stream_loop','-1',
            '-i',str(path.resolve()),'-an','-vf',vf,'-pix_fmt','rgb24',
            '-f','rawvideo','pipe:1']
    with subprocess.Popen(args, stdout=subprocess.PIPE) as proc:
        try:
            while True:
                raw = proc.stdout.read(w*h*3)
                if len(raw) != w*h*3:
                    raise ValueError('FFmpeg interrompido. Verifique o arquivo.')
                yield encode(Image.frombytes('RGB', (w,h), raw))
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                proc.kill()


def run(port, args):
    data = query(port)
    w, h = data.get('width'), data.get('height')
    version = str(data.get('version', '?'))
    print(f"Modelo: {data.get('model','?')} | Resolução: {w}×{h} | Firmware: {version}")
    if args.action == 'info':
        return
    if not all(type(n) is int and 1 <= n <= 4096 for n in (w,h)):
        raise ValueError('Resolução inválida. Reprodução cancelada.')
    match = re.fullmatch(r'(\d+)\.(\d+)(?:\.\d+)*', version)
    if not match or tuple(map(int, match.groups())) <= (2,8):
        raise ValueError('Esta versão requer firmware identificado acima de 2.8.')
    stream = frames(args.file, w, h, args.fps)
    try:
        for i, packet in enumerate(stream):
            if i == 0:
                port.write(command(17))
                print('Enviando padrão de teste.' if args.file is None else 'Reproduzindo em loop. Ctrl+C para parar.')
            start = time.monotonic()
            for offset in range(0,len(packet),20480):
                chunk = packet[offset:offset+20480]
                if port.write(chunk) != len(chunk):
                    raise IOError('Escrita serial incompleta.')
            time.sleep(max(0, start + 1/args.fps - time.monotonic()))
    finally:
        stream.close()


def main():
    import serial
    from serial.tools import list_ports
    parser = argparse.ArgumentParser(description='Noru LCD • HONGTAI')
    parser.set_defaults(file=None, fps=10)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('info')
    commands.add_parser('test')
    play = commands.add_parser('play')
    play.add_argument('file', type=Path)
    play.add_argument('--fps', type=int, default=10, choices=range(1,31))
    args = parser.parse_args()
    devices = [d.device for d in list_ports.comports() if (d.vid,d.pid)==(0x33c3,0x7792)]
    if len(devices) != 1:
        raise ValueError(f'Esperava uma tela 33c3:7792. Encontradas: {devices}. Confira a captura da VM.')
    print('Porta:', devices[0])
    with serial.Serial(devices[0], 2000000, timeout=.2, write_timeout=2, exclusive=True) as port:
        time.sleep(.25)
        run(port,args)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print('\nEncerrado.')
    except (OSError, ValueError, ImportError) as exc:
        sys.exit(f'Erro: {exc}')
