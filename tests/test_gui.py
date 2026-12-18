import os
from contextlib import nullcontext
from pathlib import Path
import shutil
import tempfile
import time
import unittest
from unittest.mock import patch

from PIL import Image
from test_lcd import Panel

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    import studio
except ModuleNotFoundError as exc:
    if exc.name != "PySide6":
        raise
    studio = None


@unittest.skipUnless(studio and shutil.which("ffmpeg"), "Requer PySide6 e FFmpeg")
class StudioTests(unittest.TestCase):
    def setUp(self):
        self.app = studio.QApplication.instance() or studio.QApplication([])
        self.window = studio.Studio()
        self.window.show()

    def wait_until(self, condition):
        end = time.monotonic() + 8
        while not condition():
            self.app.processEvents()
            time.sleep(.01)
            self.assertLess(time.monotonic(), end, self.window.status.text())

    def tearDown(self):
        self.window.close()
        self.wait_until(lambda: self.window.task is None)

    def test_preview_and_stop(self):
        panel = Panel()
        w = self.window
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                studio, "open_panel", return_value=nullcontext(panel)) as usb:
            path = Path(tmp) / "minha imagem.png"
            Image.new("RGB", (64, 48), "purple").save(path)
            w.load(path)
            self.wait_until(lambda: w.task is None)
            usb.assert_not_called()
            self.assertFalse(w.image.isNull())
            self.assertEqual(w.fps.value(), 1)
            w.play.click()
            self.wait_until(lambda: w.status.text() == "Transmitindo em loop")
            w.halt.click()
            self.wait_until(lambda: w.task is None)
            self.assertGreater(len(panel.sent), 2)
            self.assertTrue(w.play.isEnabled())

    def test_usb_error(self):
        with patch.object(studio, "open_panel", side_effect=PermissionError("Sem acesso")):
            self.window.detect.click()
            self.wait_until(lambda: self.window.task is None)
            self.assertEqual(self.window.status.text(), "Sem acesso")
            self.assertTrue(self.window.browse.isEnabled())
