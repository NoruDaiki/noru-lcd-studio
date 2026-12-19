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


class DeviceTests(unittest.TestCase):
    def test_only_matching_usb(self):
        from unittest.mock import patch
        from controller.device import matching_ports, select_device
        ports = [SimpleNamespace(vid=v, pid=p, device=f"/dev/ttyACM{i}")
                 for i, (v, p) in enumerate([(1, 0x7792), (0x33c3, 1), (0x33c3, 0x7792)])]
        tools = SimpleNamespace(list_ports=SimpleNamespace(comports=lambda: ports))
        with patch.dict("sys.modules", {"serial.tools": tools}):
            self.assertEqual(select_device(matching_ports()), "/dev/ttyACM2")

    def test_requires_one_panel(self):
        from controller.device import select_device
        for ports in ([], [object(), object()]):
            with self.assertRaises(ValueError):
                select_device(ports)

    def test_access_error(self):
        from unittest.mock import Mock, patch
        from controller.device import open_panel
        serial = Mock()
        serial.Serial.side_effect = PermissionError(13, "Permission denied")
        with patch.dict("sys.modules", {"serial": serial}), patch(
            "controller.device.matching_ports", return_value=[SimpleNamespace(device="/dev/ttyACM1")]
        ):
            with self.assertRaisesRegex(PermissionError, "70-noru-lcd.rules"):
                open_panel()

    def test_exclusive_serial_lock_and_release(self):
        import os
        import pty
        from unittest.mock import patch
        from controller.device import open_panel
        master, slave = pty.openpty()
        self.addCleanup(os.close, master)
        self.addCleanup(os.close, slave)
        port = SimpleNamespace(device=os.ttyname(slave))
        with patch("controller.device.matching_ports", return_value=[port]):
            with open_panel() as first:
                with self.assertRaisesRegex(OSError, "ocupada"):
                    open_panel()
                self.assertTrue(first.is_open)
            with open_panel() as second:
                self.assertTrue(second.is_open)

    def test_transient_busy(self):
        from unittest.mock import patch
        from controller.device import open_panel
        port = SimpleNamespace(device="/dev/ttyACM0")
        with patch("controller.device.matching_ports", return_value=[port]), patch(
            "serial.Serial", side_effect=[BlockingIOError(11, "busy"), "ready"]
        ) as serial:
            self.assertEqual(open_panel(), "ready")
            self.assertEqual(serial.call_count, 2)
            self.assertTrue(serial.call_args.kwargs["exclusive"])
