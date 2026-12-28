"""Repaint lettering on the voxel models the game shows in place of some tiles.

Only colours change: the shape, pivot and detail levels of every model stay as they were.
A model face usually matches its tile pixel for pixel, so the drawing of that tile is reused.
"""
import struct

import numpy as np

import bloodfmt
import recipes
from artwork import CLEAR, Canvas
from settings import KPF_MODELS, MODEL_LIST

# How a face is seen. axis: looked along; far: seen from the high end; mirror: flip left and right.
FRONT, BACK, TOP = (1, True, False), (1, False, True), (2, False, True)


class Model:
    def __init__(self, data):
        self.data = bytearray(data)
        self.palette = np.frombuffer(data[-768:], np.uint8).reshape(-1, 3).astype(int) * 255 // 63
        self.levels, start = [], 0
        while start < len(data) - 768:
            size, *shape = struct.unpack_from('<4i', data, start)
            self.levels.append((shape, self._voxels(data, start + 28, shape)))
            start += 4 + size
        if start != len(data) - 768:
            raise ValueError('unexpected model layout')

    @staticmethod
    def _voxels(data, base, shape):
        """Return {(x, y, z): place of its colour in the file}."""
        wide, deep, _ = shape
        columns = struct.unpack_from(f'<{wide + 1}i', data, base)
        rows = np.frombuffer(data, '<u2', wide * (deep + 1), base + 4 * (wide + 1)).reshape(wide, deep + 1)
        places = {}
        for x in range(wide):
            for y in range(deep):
                at, end = (base + columns[x] + int(rows[x, y + k]) for k in (0, 1))
                while at < end:
                    top, count = data[at], data[at + 1]
                    places |= {(x, y, top + k): at + 3 + k for k in range(count)}
                    at += 3 + count
        return places

    def face(self, view):
        """Palette indices of one side and the voxel behind every pixel."""
        axis, far, mirror = view
        shape, places = self.levels[0]
        across, down = [(1, 2), (0, 2), (1, 0)][axis]
        image = np.full((shape[down], shape[across]), CLEAR, np.uint8)
        seen = {}
        for voxel in places:
            at = voxel[down], shape[across] - 1 - voxel[across] if mirror else voxel[across]
            if at not in seen or (voxel[axis] > seen[at][axis]) == far:
                seen[at] = voxel
        for at, voxel in seen.items():
            image[at] = self.data[places[voxel]]
        return image, seen

    def recolour(self, colours):
        """Set {voxel: palette index}; coarser detail levels take the average of what they cover."""
        for level, (_, places) in enumerate(self.levels):
            blocks = {}
            for (x, y, z), colour in colours.items():
                blocks.setdefault((x >> level, y >> level, z >> level), []).append(colour)
            for voxel, group in blocks.items():
                if voxel in places:
                    mean = self.palette[group].mean(0)
                    best = group[0] if len(set(group)) == 1 else \
                        int(np.square(self.palette[:CLEAR] - mean).sum(1).argmin())
                    self.data[places[voxel]] = best


def red_paint(p):
    return (p[..., 0] > 70) & (p[..., 0] > p[..., 1] * 2.4)


def crate(c):
    """New boards inside the frame, as no clean ones are left between the thick letters."""
    y, x = np.indices(c.solid.shape)
    inside = c.region((4, 3, 36, 16))
    c.scatter(inside, (51, 19, 0), (43, 19, 12), (59, 27, 7))
    c.scatter(inside & (y > 5) & (y < 14) & (x % 4 != 0), (67, 35, 27), (71, 35, 7), (79, 43, 31))
    c.scatter(inside & ((x % 8 == 0) | (y == 15)), (23, 14, 10), (19, 19, 19))
    c.text('炸药', 20, 9.5, 11, 'sans', gap=3, fill=(107, 0, 0), noise=.1, outline=(19, 12, 10), sharp=1.8)


def crate_lid(c):
    """DANGER runs from corner to corner of the lid."""
    c.erase((3, 6, 29, 35), red_paint, along='v', soft=1)
    c.text('危险', 16, 20, 13, 'sans', gap=2, angle=-45, fill=(135, 0, 0), noise=.1, sharp=2.4)


def barrel(c):
    """The hoops give up one row of colour each, so that the plank between them can hold the word."""
    c.erase((4, 13, 27, 19), red_paint, along='h', soft=1)
    c.rgb[12], c.rgb[19] = c.rgb[13], c.rgb[18]
    c.changed[12] = c.solid[12]
    c.changed[19] = c.solid[19]
    c.small('炸药', 15.5, 16, height=6, gap=2, fill=(135, 20, 5), noise=.2)


def barrel_lid(c):
    c.erase((8, 8, 23, 23), red_paint, grow=0, along='v', soft=1)
    c.small('炸', 15.5, 15.5, height=10, fill=(171, 43, 11), noise=.1)


def drum(c):
    ink = dict(fill=(47, 47, 47), noise=.15, strength=.9, warp=recipes.on_drum(28, 27), sharp=1.7, bold=.3)
    grain = (20, 33, 40, 37)
    c.heal((18, 37, 54, 47), whole=True, follow='v', power=.5, grain=grain)
    c.text('当心', 36, 41.5, 12, 'sans', gap=2, **ink)
    c.heal((26, 57, 54, 66), whole=True, follow='v', power=.5, grain=grain)
    c.text('有毒', 35.5, 61, 13, 'sans', gap=1, **{**ink, 'bold': 0, 'sharp': 2.2, 'fill': (36, 36, 36)})


def waste(c):
    c.keep((2, 18, 33, 44), lambda p: p[..., 0] > p[..., 1] * 1.35)
    c.heal((3, 27, 33, 36), whole=True, follow='v', power=.5, grain=(6, 36, 20, 42))
    c.text('废物', 17.5, 31.5, 13, 'sans', gap=0, fill=(47, 47, 51), noise=.15, strength=.9, sharp=1.8,
           warp=recipes.on_drum(17, 16))
    c.release()


def armour_piercing(c):
    c.erase((2, 2, 35, 17), 'dark', 6, grow=1, soft=1.5)
    c.text('穿甲', 18.5, 9.5, 12, gap=3, fill=(24, 24, 24), noise=0)


def bullets(c):
    c.sample((4, 19, 33, 27), 'dark', 12)
    c.erase((4, 19, 33, 27), 'dark', 7, grow=0, along='h', soft=1.5)
    c.small('子弹', 18.5, 23.5, gap=3, fill=(24, 24, 24))


flares = recipes.flare_box(5, (15, 15, 15))


def shells(c):
    recipes.plate(c, (4, 19, 34, 28), [(51, 23, 11), (59, 27, 20), (47, 20, 16)], 3)
    c.small('散弹', 18.5, 23, height=7, gap=3, fill=(171, 115, 71), noise=.1)


# tile: [(side, recipe or None for the tile's own, (left, top) of the face inside the tile)]
FACES = {
    201: [(FRONT, drum, (0, 0))],
    431: [(FRONT, None, (0, 0))],
    505: [(FRONT, waste, (0, 0))],
    575: [(FRONT, None, (0, 0))],
    633: [(FRONT, None, (0, 0))],
    658: [(FRONT, None, (0, 0))],
    701: [(FRONT, None, (0, 0))],
    704: [(FRONT, None, (0, 0))],
    706: [(FRONT, None, (0, 0))],
    801: [(FRONT, None, (0, 0)), (BACK, None, (5, 0))],
    809: [(FRONT, crate, (0, 0)), (BACK, crate, (0, 0)), (TOP, crate_lid, (0, 0))],
    812: [(FRONT, shells, (0, 0))],
    814: [(FRONT, bullets, (0, 0))],
    815: [(FRONT, bullets, (0, 0)), (BACK, armour_piercing, (0, 0))],
    816: [(FRONT, flares, (0, 0)), (BACK, flares, (0, 0))],
    819: [(FRONT, None, (0, 4)), (BACK, None, (0, 4))],
    905: [(FRONT, None, (0, 0))],
    907: [(FRONT, barrel, (0, 0)), (BACK, barrel, (0, 0)), (TOP, barrel_lid, (0, 0))],
    1159: [(FRONT, None, (4, 0))],
}
ROUND = {201, 505}    # drums: the letters go on around the side
THIN = {431, 633, 658, 905}  # boards: the back shows the same lettering through


def repaint(number, data, font_dir):
    model = Model(data)
    colours = {}
    _, places = model.levels[0]
    for view, recipe, (left, top) in FACES[number]:
        image, seen = model.face(view)
        tile = np.full((image.shape[0] + top, image.shape[1] + left), CLEAR, np.uint8)
        tile[top:, left:] = image
        canvas = Canvas(tile, model.palette, font_dir, number)
        (recipe or recipes.BASE[number])(canvas)
        out = canvas.result()[top:, left:]
        for y, x in zip(*np.nonzero((out != image) & (out != CLEAR) & (image != CLEAR))):
            colours[seen[y, x]] = int(out[y, x])
    if not colours:
        raise SystemExit(f'model {number}: nothing was drawn')
    if number in ROUND | THIN:
        middle = 0 if number in THIN else model.levels[0][0][1] / 2
        wanted = {(x, z): colour for (x, _, z), colour in colours.items()}
        colours |= {v: wanted[v[0], v[2]] for v in places if v[1] >= middle and (v[0], v[2]) in wanted}
    model.recolour(colours)
    return bytes(model.data)


def read_defs(data):
    """Return {tile: [(key, value)]} and the source name kept with every entry."""
    count, _ = struct.unpack_from('<2i', data)
    at, entries = 8, {}

    def word():
        nonlocal at
        end = data.index(b'\0', at)
        text, at = data[at:end], end + 1
        return text

    for _ in range(count):
        number, one = struct.unpack_from('<2i', data, at)
        at += 8
        name = word()
        pairs, = struct.unpack_from('<i', data, at)
        at += 4
        entries[number] = one, name, [(word(), word()) for _ in range(pairs)]
    if at != len(data):
        raise ValueError('unexpected model list layout')
    return entries


def write_defs(entries):
    out = [struct.pack('<2i', len(entries), 0)]
    for number, (one, name, pairs) in entries.items():
        out.append(struct.pack('<2i', number, one) + name + b'\0' + struct.pack('<i', len(pairs)))
        out += [key + b'\0' + value + b'\0' for key, value in pairs]
    return b''.join(out)


def render(source, game, font_dir):
    """Models from the .kpf keep their name; those from BLOOD.RFF are added to the list of models."""
    rff = bloodfmt.read_rff(game / 'BLOOD.RFF')
    by_id = {entry[0]: entry[2] for name, entry in rff.items() if name.endswith('.KVX')}
    table = np.fromfile(game / 'VOXEL.DAT', '<i2')
    entries = read_defs(source[MODEL_LIST])
    origin = next(iter(entries.values()))[1]
    files = {}
    for number in FACES:
        if name := KPF_MODELS.get(number):
            data = source[name]
        else:
            name, data = f'voxels/cn_{number:04}.kvx', by_id[int(table[number])]
            entries[number] = 1, origin, [(b'filename', name.encode())]
        files[name] = repaint(number, data, font_dir)
    files[MODEL_LIST] = write_defs(entries)
    return files
