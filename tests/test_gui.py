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
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.settings = studio.QSettings(self.temp.name + "/test.ini", studio.QSettings.Format.IniFormat)
        self.window = studio.Studio(settings=self.settings)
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

    def test_login_and_pause(self):
        w = self.window
        path = Path(self.temp.name) / "img.png"
        Image.new("RGB", (80, 80), "red").save(path)
        w.load(path)
        self.wait_until(lambda: w.task is None)
        w.fps.setValue(30)
        w.close()
        with patch.object(studio, "open_panel", return_value=nullcontext(Panel())):
            self.window = w = studio.Studio(autostart=True, settings=self.settings)
            self.wait_until(lambda: w.pause.isEnabled())
            self.assertEqual(w.path, path)
            self.assertEqual(w.fps.value(), 30)
            w.pause.click()
            self.assertEqual(w.pause.text(), "Retomar")
            w.pause.click()
            self.assertFalse(w.task.paused.is_set())
            w.halt.click()
            self.wait_until(lambda: w.task is None)

    def test_missing_saved_media(self):
        self.window.close()
        self.settings.setValue("media", self.temp.name + "/missing.gif")
        self.window = studio.Studio(autostart=True, settings=self.settings)
        self.assertIsNone(self.window.task)
        self.assertIn("indisponível", self.window.status.text())

    def test_rotation_preview_and_restore(self):
        path = Path(self.temp.name) / "portrait.png"
        Image.new("RGB", (60, 100), "white").save(path)
        w = self.window
        w.load(path)
        self.wait_until(lambda: w.task is None)
        self.assertLess(w.image.toImage().pixelColor(125, 300).red(), 20)
        w.right.click()
        self.wait_until(lambda: w.task is None)
        self.assertGreater(w.image.toImage().pixelColor(125, 300).red(), 230)
        w.close()
        self.window = studio.Studio(settings=self.settings)
        self.wait_until(lambda: self.window.task is None)
        self.assertEqual(self.window.rotation, 90)
        self.assertGreater(self.window.image.toImage().pixelColor(125, 300).red(), 230)

    def test_rotation_buttons_wrap_and_save(self):
        w = self.window
        for button, angles in [(w.left, [270, 180, 90, 0]), (w.right, [90, 180, 270, 0])]:
            self.assertFalse(button.icon().isNull())
            for angle in angles:
                button.click()
                self.assertEqual(w.angle.text(), f"{angle}°")
                self.assertEqual(self.settings.value("rotation", type=int), angle)

    def test_multiple_clicks_during_preview(self):
        path = Path(self.temp.name) / "portrait.png"
        Image.new("RGB", (60, 100), "white").save(path)
        w = self.window
        w.load(path)
        for _ in range(3):
            w.right.click()
        self.wait_until(lambda: w.task is None)
        self.assertEqual(w.angle.text(), "270°")
        self.assertGreater(w.image.toImage().pixelColor(125, 300).red(), 230)

    def test_second_launch_restores_existing_window(self):
        first = studio.Instance(self.temp.name)
        second = studio.Instance(self.temp.name)
        self.assertTrue(first.acquire())
        self.addCleanup(first.close)
        first.attach(self.window)
        self.window.hide()
        self.assertFalse(second.acquire(automatic=True))
        self.app.processEvents()
        self.assertFalse(self.window.isVisible())
        self.assertFalse(second.acquire())
        self.wait_until(self.window.isVisible)
        first.close()
        self.assertTrue(second.acquire())
        second.close()
