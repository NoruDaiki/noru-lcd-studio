from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from types import SimpleNamespace
import os
import time
import unittest
from unittest.mock import patch

from PIL import Image
from controller import media, player, startup
from test_lcd import Panel


class PlaybackTests(unittest.TestCase):
    def test_hold_and_continue(self):
        paused = Event()
        port = Panel()
        times = []

        def write(packet):
            size = Panel.write(port, packet)
            if len(port.sent) > 2:
                times.append(time.monotonic())
                if len(times) == 1:
                    paused.set()
                elif len(times) == 2:
                    paused.clear()
            return size

        port.write = write
        args = SimpleNamespace(action="play", file=None, fps=30)
        stream = (x for x in [b"one", b"two"])
        with patch.object(player, "frames", return_value=stream):
            player.run(port, args, paused=paused)
        self.assertEqual(port.sent[2:], [player.wrap_jpeg(x) for x in
                                         (b"one", b"one", b"two")])
        self.assertGreaterEqual(times[1] - times[0], .95)

    def test_static_cache(self):
        with TemporaryDirectory() as folder:
            for ext in ("png", "jpg"):
                path = Path(folder) / ("still." + ext)
                Image.new("RGB", (40, 20), "navy").save(path)
                with patch.object(media, "encode", wraps=media.encode) as encode:
                    stream = media.frames(path, 100, 60, 1)
                    self.assertIs(next(stream), next(stream))
                    stream.close()
                    encode.assert_called_once()

    def test_startup_toggle(self):
        with TemporaryDirectory() as folder, patch.dict(os.environ, {"XDG_CONFIG_HOME": folder}):
            startup.configure(True)
            self.assertIn('studio.py" --autostart', startup.entry().read_text())
            startup.configure(False)
            self.assertFalse(startup.entry().exists())
