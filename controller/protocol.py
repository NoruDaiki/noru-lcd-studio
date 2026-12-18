"""Pacotes HONGTAI. Referência em docs/PROTOCOL.md do serial-lcd-panel-client."""
import json
import struct
import time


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



def wrap_jpeg(jpeg):
    packet = struct.pack('<I', len(jpeg)) + jpeg
    return packet + checksum(packet)
