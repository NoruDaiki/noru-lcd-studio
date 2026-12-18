import io
import json
import unittest
from types import SimpleNamespace

from PIL import Image

import noru_lcd as lcd


class Panel:
    def __init__(self, corrupt=False):
        data = dict(width=1024, height=600, version="3.6")
        payload = json.dumps(dict(cmd="info", data=data)).encode()
        msg = b"\x55\xaa" + (len(payload)+7).to_bytes(2,"little") + b"\x06" + payload
        trailer = (sum(msg) + int(corrupt)).to_bytes(2, "little")
        self.stream = io.BytesIO(b"noise" + msg + trailer)
        self.sent = []

    def reset_input_buffer(self):
        pass

    def read(self, size):
        return self.stream.read(min(3, size))

    def write(self, packet):
        self.sent.append(packet)
        return len(packet)


class ProtocolTests(unittest.TestCase):
    def test_info_only(self):
        port = Panel()
        self.assertEqual(lcd.query(port), dict(width=1024, height=600, version="3.6"))
        self.assertEqual(port.sent, [bytes.fromhex("55 aa 07 00 06 0c 01")])

    def test_reject_bad_checksum(self):
        with self.assertRaisesRegex(ValueError, "Checksum"):
            lcd.query(Panel(corrupt=True))

    def test_pattern(self):
        port = Panel()
        lcd.run(port, SimpleNamespace(action="test", file=None, fps=10))
        self.assertEqual(port.sent[1], bytes.fromhex("55 aa 07 00 11 17 01"))
        frame = b"".join(port.sent[2:])
        self.assertEqual(int.from_bytes(frame[:4], "little"), len(frame)-6)
        self.assertEqual(int.from_bytes(frame[-2:], "little"), sum(frame[:-2]) & 65535)
        with Image.open(io.BytesIO(frame[4:-2])) as image:
            self.assertEqual(image.format, "JPEG")
            self.assertEqual(image.size, (1024, 600))
            image.load()
