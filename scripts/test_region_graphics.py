import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from convert_hoenn_graphics import pad_sheet, rendered_entry, palette
from convert_hoenn_tilesets import write_palettes


class GraphicsTests(unittest.TestCase):
    def test_palette_export_satisfies_firered_sixteen_bank_header(self):
        colors = [(8, 16, 24)] * 16
        with TemporaryDirectory() as folder:
            root = Path(folder)
            write_palettes(root, {0: colors, 12: colors})
            self.assertEqual(palette(root / 'palettes/12.pal'), colors)
            for bank in range(16):
                self.assertEqual(len(palette(root / f'palettes/{bank:02}.pal')), 16)
            for bank in (13, 14, 15):
                self.assertEqual(palette(root / f'palettes/{bank:02}.pal'), [(0, 0, 0)] * 16)

    def test_flips_transparency_and_palette(self):
        sheet = Image.new('P', (8, 8), 0)
        sheet.putpixel((0, 0), 1)
        palettes = {2: [(0, 0, 0), (255, 0, 0)] + [(0, 0, 0)] * 14}
        for flip, pos in [(0, 0), (0x400, 7), (0x800, 56), (0xC00, 63)]:
            result = rendered_entry(0x2000 | flip, sheet, sheet, 512, palettes)
            self.assertEqual(result[pos], (255, 0, 0))
            self.assertEqual(result.count(None), 63)

    def test_padding_preserves_pixels_and_rejects_non_4bpp(self):
        sheet = Image.new('P', (128, 8), 3)
        padded = pad_sheet(sheet, 640)
        self.assertEqual(padded.size, (128, 320))
        self.assertEqual(padded.getpixel((127, 7)), 3)
        self.assertEqual(padded.getpixel((0, 8)), 0)
        sheet.putpixel((0, 0), 16)
        with self.assertRaises(ValueError):
            pad_sheet(sheet, 640)


if __name__ == '__main__':
    unittest.main()
