"""Render the redrawn tiles and the logo from the game's own images."""
import io

import numpy as np
from PIL import Image

import bloodfmt
import logo
import recipes
from artwork import CLEAR, Canvas
from settings import ADDONS, KPF_TILES, LOGO


def png(image, **options):
    data = io.BytesIO()
    image.save(data, 'PNG', **options)
    return data.getvalue()


def tile_png(indices, palette):
    """The engine takes the palette index of every pixel, so the full palette stays in order."""
    image = Image.fromarray(indices)
    image.putpalette(palette.astype(np.uint8).tobytes())
    return png(image, bits=8)


def tile_name(number):
    return f'tiles/{number:04}.png'


class Tiles:
    """Tiles of one folder with .art files, as arrays of palette indices."""

    def __init__(self, game, folder):
        self.folder, self.sets = game / folder, {}

    def get(self, number):
        name = f'tiles{number // 256:03}.art'
        if name not in self.sets:
            path = self.folder / name
            self.sets[name] = bloodfmt.read_art(path) if path.exists() else {}
        entry = self.sets[name].get(number)
        if not entry or not entry[0] * entry[1]:
            return None
        width, height, _, data = entry
        return np.frombuffer(data, np.uint8).reshape(width, height).T.copy()


def render(source, game, font_dir):
    """Return {package path: {entry name: bytes}} for the game and for each add-on.

    A tile in a package replaces the tile of that number in every add-on too. Where an add-on
    has a different picture under the same number, its own package puts the right one back.
    """
    palette = np.frombuffer(bloodfmt.read_rff(game / 'BLOOD.RFF')['BLOOD.PAL'][2][:768], np.uint8).reshape(-1, 3)

    def draw(number, indices, table):
        canvas = Canvas(indices, palette, font_dir, number)
        table[number](canvas)
        out = canvas.result()
        if out.shape != indices.shape or np.array_equal(out, indices):
            raise SystemExit(f'tile {number}: nothing was drawn')
        return tile_png(out, palette)

    base = Tiles(game, '.')
    main = {}
    for number in sorted(recipes.BASE):
        if number in KPF_TILES:
            image = Image.open(io.BytesIO(source[tile_name(number)]))
            if image.mode != 'P' or image.getpalette() != palette.ravel().tolist():
                raise SystemExit(f'tile {number}: unexpected palette')
            indices = np.asarray(image).copy()
        else:
            indices = base.get(number)
        main[tile_name(number)] = draw(number, indices, recipes.BASE)
    main[LOGO] = png(logo.redraw(Image.open(io.BytesIO(source[LOGO])), font_dir))

    packages = {'': main}
    for addon in ADDONS:
        table = {'Cryptic Passage': recipes.CRYPTIC, 'MARROW': recipes.MARROW}.get(addon, {})
        tiles, files = Tiles(game, f'addons/{addon}'), {}
        for number in sorted(recipes.BASE.keys() | table.keys()):
            indices = tiles.get(number)
            if number in table:
                files[tile_name(number)] = draw(number, indices, table)
            elif indices is not None and not np.array_equal(indices, base.get(number)):
                files[tile_name(number)] = tile_png(indices, palette)
        packages[addon] = files
    return packages


def check(data):
    image = Image.open(io.BytesIO(data))
    image.load()
    return image.mode == 'P' and len(image.getpalette()) == 768
