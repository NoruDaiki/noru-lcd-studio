from contextlib import closing
from io import BytesIO
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from PIL import Image
from controller.media import frames


class RotationTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "portrait.png"
        image = Image.new("RGB", (60, 100), "blue")
        image.paste("red", (0, 0, 60, 50))
        image.save(self.source)

    def check_angles(self, path):
        for angle, red, blue in [
            (0, (80, 20), (80, 80)), (90, (130, 50), (30, 50)),
            (180, (80, 80), (80, 20)), (270, (30, 50), (130, 50)),
        ]:
            with self.subTest(angle=angle, path=path):
                with closing(frames(path, 160, 100, 15, rotation=angle)) as stream:
                    jpeg = next(stream)
                with Image.open(BytesIO(jpeg)) as result:
                    self.assertEqual(result.size, (160, 100))
                    self.assertGreater(result.getpixel(red)[0], 200)
                    self.assertGreater(result.getpixel(blue)[2], 200)

    def test_static(self):
        self.check_angles(self.source)
        jpg = self.source.with_suffix(".jpg")
        with Image.open(self.source) as image:
            image.save(jpg)
        self.check_angles(jpg)

    @unittest.skipUnless(shutil.which("ffmpeg"), "Requer FFmpeg")
    def test_animation(self):
        for ext in (".gif", ".mp4"):
            path = self.source.with_suffix(ext)
            subprocess.run(["ffmpeg", "-loglevel", "error", "-loop", "1", "-i",
                            str(self.source), "-t", "0.4", str(path)], check=True)
            self.check_angles(path)
