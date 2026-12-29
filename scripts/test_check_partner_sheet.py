"""Use geometric fixtures only. No game data or network access required."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image

if __package__:
    from .check_partner_sheet import check_sheet
else:
    from check_partner_sheet import check_sheet


class SheetTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "shapes.png"
        self.image = Image.new("RGBA", (96, 32))
        for x in range(3):
            self.image.paste((0, 0, 0, 255), (32*x, 0, 32*x + 1 + x, 1))

    def check(self):
        self.image.save(self.path)
        return check_sheet(self.path)

    def test_horizontal_and_vertical_grids(self):
        self.assertEqual(self.check(), [])
        self.image = self.image.rotate(90, expand=True)
        self.assertEqual(self.check(), [])

    def test_indexed_transparency(self):
        self.image = self.image.convert("P", palette=Image.Palette.ADAPTIVE)
        self.assertEqual(self.check(), [])

    def test_grid_size_and_count(self):
        for size in ((64, 32), (97, 32), (96, 33)):
            self.image = Image.new("RGBA", size)
            self.assertIn("32x32", self.check()[0])

    def test_alpha_errors(self):
        self.image.paste((0, 0, 0, 255), (0, 0, 32, 32))
        self.image.putpixel((33, 3), (0, 0, 0, 128))
        self.image.paste((0, 0, 0, 0), (64, 0, 96, 32))
        self.assertEqual(self.check(), [
            "frame 1 lacks transparent background pixels",
            "frame 2 has partial transparency",
            "frame 3 is empty",
        ])

    def test_duplicate_after_quantization(self):
        self.image.paste((12, 40, 73, 0), (64, 0, 96, 32))
        self.image.putpixel((64, 0), (7, 7, 7, 255))
        self.assertEqual(self.check(), ["frame 3 duplicates frame 1"])

    def test_shared_palette_limit(self):
        for i in range(1, 15):
            self.image.putpixel(((i % 3) * 32, i), (8*i, 0, 0, 255))
        self.assertEqual(self.check(), [])
        self.image.putpixel((33, 15), (120, 0, 0, 255))
        self.assertIn("16 visible colors", self.check()[0])


if __name__ == "__main__":
    unittest.main()
