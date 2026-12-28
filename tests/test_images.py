import io
import sys
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import images  # noqa: E402
import small_glyphs  # noqa: E402
from artwork import CLEAR, Canvas  # noqa: E402

PALETTE = np.repeat(np.arange(256)[:, None], 3, 1).astype(np.uint8)


def plate():
    """A grey plate with a dark word-like bar and a transparent corner."""
    tile = np.random.default_rng(1).integers(118, 126, (24, 60)).astype(np.uint8)
    tile[8:16, 20:40] = 10
    tile[:3, :3] = CLEAR
    return tile


class CanvasTest(unittest.TestCase):
    def canvas(self):
        return Canvas(plate(), PALETTE, ROOT / 'build/fonts', 7)

    def test_untouched_tile_is_identical(self):
        self.assertTrue(np.array_equal(self.canvas().result(), plate()))

    def test_erase_removes_the_word_only(self):
        c = self.canvas()
        c.erase((10, 4, 50, 20), 'dark', 40)
        out = c.result()
        self.assertGreater(out[8:16, 20:40].min(), 100)
        self.assertTrue(np.array_equal(out[:, :10], plate()[:, :10]))

    def test_only_colours_of_the_tile_are_used(self):
        c = self.canvas()
        c.erase((10, 4, 50, 20), 'dark', 40)
        c.small('子弹', 30, 12, fill=(10, 10, 10))
        self.assertLessEqual(set(np.unique(c.result())), set(np.unique(plate())))

    def test_same_seed_same_picture(self):
        runs = [self.canvas().erase((10, 4, 50, 20), 'dark', 40).result() for _ in range(2)]
        self.assertTrue(np.array_equal(*runs))

    def test_png_keeps_the_indices(self):
        data = images.tile_png(plate(), PALETTE)
        self.assertTrue(images.check(data))
        self.assertTrue(np.array_equal(np.asarray(Image.open(io.BytesIO(data))), plate()))


class GlyphTest(unittest.TestCase):
    def test_rows_have_one_width(self):
        for char in small_glyphs.GLYPHS:
            self.assertEqual(len({len(r) for r in small_glyphs.rows(char)}), 1, char)


if __name__ == '__main__':
    unittest.main()
