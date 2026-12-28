"""Remove lettering from a tile, rebuild the surface under it and draw new lettering.

A recipe is a function that receives a Canvas. Coordinates are tile pixels. Colours of the
original letters are measured before they are erased and reused for the new ones.
"""
import math
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import small_glyphs

LUMA = np.array([0.3, 0.59, 0.11])
CLEAR = 255  # palette index the engine treats as a hole

# Short names used by the recipes: file and weight
FACES = {
    'pixel': ('fusion-pixel-12px-monospaced-zh_hans.ttf', None),
    'sans': ('NotoSansSC-VF.ttf', 700),
    'black': ('NotoSansSC-VF.ttf', 900),
    'serif': ('NotoSerifSC-VF.ttf', 900),
    'poster': ('ZCOOLQingKeHuangYou-Regular.ttf', None),
    'toy': ('ZCOOLKuaiLe-Regular.ttf', None),
    'carved': ('ZCOOLXiaoWei-Regular.ttf', None),
    'brush': ('MaShanZheng-Regular.ttf', None),
    'scrawl': ('LongCang-Regular.ttf', None),
    'marker': ('LXGWMarkerGothic-Regular.ttf', None),
    'pen': ('LXGWWenKaiGB-Medium.ttf', None),
}


def blur(field, sx, sy):
    """Gaussian blur of an H x W x C array with separate strengths per axis."""
    for axis, sigma in ((1, sx), (0, sy)):
        if sigma <= 0:
            continue
        reach = max(1, int(sigma * 3))
        k = np.exp(-0.5 * (np.arange(-reach, reach + 1) / sigma) ** 2)
        k /= k.sum()
        pad = [(0, 0)] * field.ndim
        pad[axis] = (reach, reach)
        wide = np.pad(field, pad)
        out = np.zeros_like(field)
        for i, weight in enumerate(k):
            cut = [slice(None)] * field.ndim
            cut[axis] = slice(i, i + field.shape[axis])
            out += weight * wide[tuple(cut)]
        field = out
    return field


def grown(mask, steps=1, corners=True):
    for _ in range(steps):
        p = np.pad(mask, 1)
        near = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if corners:
            near |= p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
        mask = near
    return mask


def is_red(rgb):
    """Blood and rust drawn over a sign."""
    return (rgb[..., 0] > 45) & (rgb[..., 0] > rgb[..., 1] * 2) & (rgb[..., 0] > rgb[..., 2] * 2)


class Canvas:
    def __init__(self, indices, palette, faces_dir, seed):
        self.indices = indices
        self.palette = palette.astype(float)
        self.faces_dir = Path(faces_dir)
        self.rgb = self.palette[indices].copy()
        self.solid = indices != CLEAR
        self.changed = np.zeros(indices.shape, bool)
        self.rng = np.random.default_rng(seed)
        self.pool = None
        self.kept = None
        self.extra = set()

    # -- surface ---------------------------------------------------------------------------

    def region(self, box):
        x0, y0, x1, y1 = box
        area = np.zeros(self.solid.shape, bool)
        area[y0:y1, x0:x1] = True
        return area

    def find(self, box, kind, limit, near=None):
        """Pixels of the lettering: lighter, darker, either, or close to the colours in near.

        kind='column' finds dark letters on a drum, where every column has its own shade.
        kind can also be a function that takes the colours and returns a mask.
        """
        area = self.region(box) & self.solid
        if callable(kind):
            return area & kind(self.rgb)
        if kind == 'column':
            luma = np.where(area, self.rgb @ LUMA, np.nan)[:, box[0]:box[2]]
            with warnings.catch_warnings():
                warnings.simplefilter('ignore', RuntimeWarning)  # columns outside the drum are empty
                base = np.nanpercentile(luma[box[1]:box[3]], 80, axis=0)
            found = np.zeros_like(area)
            found[:, box[0]:box[2]] = luma < base - limit
            return area & found
        if near is not None:
            colours = np.atleast_2d(near)
            gap = np.min([np.abs(self.rgb - c).max(-1) for c in colours], axis=0)
            return area & (gap <= limit)
        base = np.median(self.rgb[area], axis=0)
        diff = (self.rgb - base) @ LUMA
        return area & {'light': diff > limit, 'dark': diff < -limit, 'both': np.abs(diff) > limit}[kind]

    def keep(self, box, test=is_red):
        """Hold back pixels lying over the lettering, such as blood. release() puts them back."""
        mask = self.region(box) & self.solid & test(self.rgb)
        self.kept = mask if self.kept is None else self.kept | mask
        return self

    def sample(self, box, kind='light', limit=25, near=None):
        """Measure letter colours without erasing them."""
        found = self.find(box, kind, limit, near)
        if self.kept is not None:
            found &= ~self.kept
        ys, _ = np.nonzero(found)
        colours = self.rgb[found]
        rel = (ys - ys.min()) / max(1, ys.max() - ys.min())
        self.pool = rel, colours
        return self

    def erase(self, box, kind='both', limit=14, near=None, grow=1, along=None, soft=2.5, ink=None,
              source=None, whole=False, skip=()):
        """Rebuild the surface under the lettering in box.

        along='h' or 'v' follows planks, mortar lines or the shading of a drum. A number is the
        slope of a plank that hangs askew.
        source is a box to take the texture from when nothing clean is left in this one.
        ink=(kind, limit) also measures the letter colours first.
        skip lists boxes or colour tests for things in the box that are neither text nor surface.
        """
        if ink:
            self.sample(box, *ink)
        area = self.region(box) & self.solid
        skipped = np.zeros_like(area)
        for item in skip:
            skipped |= item(self.rgb) if callable(item) else self.region(item)
        area &= ~skipped
        mask = area if whole else grown(self.find(box, kind, limit, near), grow) & area
        kept = self.kept if self.kept is not None else np.zeros_like(mask)
        mask = mask & ~kept
        clean = (self.region(source) if source else grown(area, 2)) & self.solid & ~mask & ~kept & ~skipped
        if source is None:
            clean &= area
        if clean.sum() < 6:
            raise ValueError('no clean surface left')
        slope = along if isinstance(along, (int, float)) else 0
        if slope:
            along = 'h'
            drop = np.round(np.arange(mask.shape[1]) * slope).astype(int)
            rows = (np.arange(mask.shape[0])[:, None] + drop) % mask.shape[0]
            back = (np.arange(mask.shape[0])[:, None] - drop) % mask.shape[0]
            columns = np.arange(mask.shape[1])[None, :]
            level, upright = mask, self.rgb
            mask, clean, self.rgb = mask[rows, columns], clean[rows, columns], self.rgb[rows, columns]
        sx, sy = {'h': (soft * 3, 0.45), 'v': (0.45, soft * 3)}.get(along, (soft, soft))
        weight = clean.astype(float)[..., None]
        low, norm = blur(self.rgb * weight, sx, sy), blur(weight, sx, sy)
        wide, wide_norm = blur(self.rgb * weight, sx * 5 + 2, sy * 5), blur(weight, sx * 5 + 2, sy * 5)
        mean = self.rgb[clean].mean(0)
        far = np.where(wide_norm > 1e-5, wide / np.maximum(wide_norm, 1e-5), mean)
        low = np.where(norm > 1e-3, low / np.maximum(norm, 1e-3), far)
        grain = self.rgb - low
        h, w = mask.shape
        ys, xs = np.nonzero(mask)
        todo = np.ones(len(ys), bool)
        fill = np.zeros((len(ys), 3))
        reach_x, reach_y = max(4, box[2] - box[0]), max(3, box[3] - box[1])
        if source:
            reach_x, reach_y = w, h
        for turn in range(400):
            dx = 0 if along == 'v' else int(self.rng.integers(-reach_x, reach_x + 1))
            dy = 0 if along == 'h' and turn < 300 else int(self.rng.integers(-reach_y, reach_y + 1))
            y, x = ys + dy, xs + dx
            ok = todo & (y >= 0) & (y < h) & (x >= 0) & (x < w)
            ok[ok] = clean[y[ok], x[ok]]
            fill[ok] = grain[y[ok], x[ok]]
            todo &= ~ok
            if not todo.any():
                break
        self.rgb[mask] = np.clip(low[mask] + fill, 0, 255)
        if slope:
            filled, mask, self.rgb = self.rgb[back, columns], level, upright
            self.rgb[mask] = filled[mask]
        self.changed |= mask
        return self

    def melt(self, box, kind='both', limit=14, grow=1, grain=4, within=None):
        """Fill the lettering with a smooth gradient grown inwards from its edges.

        within is a mask that keeps two surfaces apart when the lettering crosses their border.
        """
        area = self.region(box) & self.solid
        if within is not None:
            area &= within
        mask = grown(self.find(box, kind, limit), grow) & area
        x0, y0, x1, y1 = box
        cut = (slice(y0, y1), slice(x0, x1))
        hole = mask[cut]
        inside, clean = area[cut].astype(float)[..., None], (area & ~mask)[cut].astype(float)[..., None]
        part = self.rgb[cut]
        smooth = blur(part * clean, 2, 2) / np.maximum(blur(clean, 2, 2), 1e-3)
        part = np.where(hole[..., None], part[clean[..., 0] > 0].mean(0), smooth)

        def around(field):
            wide = np.pad(field, ((1, 1), (1, 1), (0, 0)))
            return wide[:-2, 1:-1] + wide[2:, 1:-1] + wide[1:-1, :-2] + wide[1:-1, 2:]

        share = np.maximum(around(inside), 1)
        for _ in range(1500):
            part[hole] = (around(part * inside) / share)[hole]
        self.rgb[mask] = np.clip(part[hole] + self.rng.normal(0, grain, (hole.sum(), 1)), 0, 255)
        self.changed |= mask
        return self

    def heal(self, box, kind='both', limit=10, near=None, grow=2, grain=None, whole=False, skip=(), follow=None, power=1.0):
        """Replace the lettering without a trace: light and shade grow inwards from the clean edge
        and whole pieces of real grain, cut from the box in grain, are laid over them.

        follow='h' or 'v' lets the shade run along planks or down a drum.
        """
        area = self.region(box) & self.solid
        for item in skip:
            area &= ~(item(self.rgb) if callable(item) else self.region(item))
        if self.kept is not None:
            area &= ~self.kept
        hole = area if whole else grown(self.find(box, kind, limit, near), grow) & area
        blocked = np.zeros_like(hole) if self.kept is None else self.kept
        x0, y0, x1, y1 = max(0, box[0] - 3), max(0, box[1] - 3), box[2] + 3, box[3] + 3
        cut = (slice(y0, y1), slice(x0, x1))
        gap = hole[cut]
        open_ = (self.solid & ~blocked & (grown(area, 2) if whole else area))[cut]
        if (open_ & ~gap).sum() < 6:  # the lettering fills the box: start from the surface around it
            open_ = (self.solid & ~blocked & (grown(area, 2) | area))[cut]
        rim = (open_ & ~gap).astype(float)[..., None]
        part = self.rgb[cut]
        sx, sy = {'h': (3, .5), 'v': (.5, 3)}.get(follow, (1.5, 1.5))
        smooth = blur(part * rim, sx, sy) / np.maximum(blur(rim, sx, sy), 1e-3)
        part = np.where(gap[..., None], part[rim[..., 0] > 0].mean(0), smooth)
        across, down = {'h': (1, .02), 'v': (.02, 1)}.get(follow, (1, 1))
        inside = open_.astype(float)[..., None]

        def around(field):
            wide = np.pad(field, ((1, 1), (1, 1), (0, 0)))
            return (wide[:-2, 1:-1] + wide[2:, 1:-1]) * down + (wide[1:-1, :-2] + wide[1:-1, 2:]) * across

        share = np.maximum(around(inside), 1e-6)
        for _ in range(1500):
            part[gap] = (around(part * inside) / share)[gap]
        a, b, c, d = grain or box
        swatch, sound = self.rgb[b:d, a:c], (self.solid & ~blocked & ~hole & (True if grain else area))[b:d, a:c]
        weight = sound.astype(float)[..., None]
        level = blur(swatch * weight, 2, 2) / np.maximum(blur(weight, 2, 2), 1e-3)
        rough = np.where(sound[..., None], swatch - level, 0)
        yy, xx = np.nonzero(hole)
        if min(rough.shape[:2]) < 8 or sound.mean() < .8:  # too little for whole pieces without a visible pattern
            loose = rough[sound] if sound.any() else np.zeros((1, 3))
            speckle = loose[self.rng.integers(0, len(loose), len(yy))]
        else:
            rough = np.concatenate([rough, rough[::-1]], 0)
            rough = np.concatenate([rough, rough[:, ::-1]], 1)
            oy, ox = self.rng.integers(0, rough.shape[0]), self.rng.integers(0, rough.shape[1])
            speckle = rough[(yy + oy) % rough.shape[0], (xx + ox) % rough.shape[1]]
        self.rgb[hole] = np.clip(part[yy - y0, xx - x0] + power * speckle, 0, 255)
        self.changed |= hole
        return self

    def copy(self, box, dx, dy):
        """Copy the pixels that lie (dx, dy) away into box."""
        x0, y0, x1, y1 = box
        self.rgb[y0:y1, x0:x1] = self.rgb[y0 + dy:y1 + dy, x0 + dx:x1 + dx].copy()
        self.changed |= self.region(box)
        return self

    def quilt(self, box, sources, size=14, step=8):
        """Cover box with overlapping patches cut from clean parts of the same surface."""
        x0, y0, x1, y1 = box
        ramp = np.minimum(np.arange(size) + 1, size - np.arange(size)) ** 2.0
        feather = np.outer(ramp, ramp)[..., None]
        total = np.zeros((y1 - y0 + size, x1 - x0 + size, 3))
        weight = np.zeros(total.shape[:2] + (1,))
        for y in range(0, y1 - y0, step):
            for x in range(0, x1 - x0, step):
                a, b, c, d = sources[self.rng.integers(len(sources))]
                sx, sy = self.rng.integers(a, c - size + 1), self.rng.integers(b, d - size + 1)
                total[y:y + size, x:x + size] += self.rgb[sy:sy + size, sx:sx + size] * feather
                weight[y:y + size, x:x + size] += feather
        self.rgb[y0:y1, x0:x1] = (total / np.maximum(weight, 1e-6))[:y1 - y0, :x1 - x0]
        self.changed |= self.region(box)
        return self

    def clear(self, box=None):
        """Make an area transparent."""
        area = self.region(box) if box else np.ones_like(self.solid)
        self.solid &= ~area
        self.changed |= area
        return self

    def release(self):
        self.rgb[self.kept] = self.palette[self.indices[self.kept]]
        self.changed &= ~self.kept
        self.solid |= self.kept
        self.kept = None
        return self

    # -- lettering -------------------------------------------------------------------------

    def face(self, name, size):
        file, weight = FACES[name]
        face = ImageFont.truetype(str(self.faces_dir / file), size)
        if weight:
            face.set_variation_by_axes([weight])
        return face

    def shape(self, text, size, face, gap=0, wide=1.0, tall=1.0, angle=0, lean=0, arc=0, wobble=0):
        """Coverage of a line of text, its visible box centred, at tile resolution times N."""
        crisp = face == 'pixel'
        n = 1 if crisp else 8
        font = self.face(face, size if crisp else round(size * n))
        glyphs = []
        for char in text:
            length = font.getlength(char)
            if char == ' ':
                glyphs.append((None, length * 0.6))
                continue
            image = Image.new('L', (int(length) + 4 * n, int(size * n * 1.6)), 0)
            pen = ImageDraw.Draw(image)
            if crisp:
                pen.fontmode = '1'
            pen.text((2 * n, int(size * n * 1.2)), char, font=font, fill=255, anchor='ls')
            glyphs.append((image, length))
        total = sum(a for _, a in glyphs) + gap * n * (len(glyphs) - 1)
        side = int(max(total * max(1, wide), size * n * 2) * 1.5) + 24 * n
        sheet = np.zeros((side, side), np.uint8)
        x = side / 2 - total / 2
        for number, (image, advance) in enumerate(glyphs):
            if image is not None:
                mid = x + advance / 2 - side / 2
                drop = arc * n * (2 * mid / max(total, 1)) ** 2
                turn = -math.degrees(math.atan(arc * n * 8 * mid / max(total, 1) ** 2)) if arc else 0
                if wobble:
                    drop += (1 if number % 2 else -1) * wobble * n
                if turn:
                    image = image.rotate(turn, Image.BICUBIC)
                left, top = round(x - 2 * n), round(side / 2 - size * n * 0.82 + drop)
                part = np.asarray(image)
                spot = sheet[top:top + part.shape[0], left:left + part.shape[1]]
                np.maximum(spot, part[:spot.shape[0], :spot.shape[1]], out=spot)
            x += advance + gap * n
        image = Image.fromarray(sheet)
        if wide != 1 or tall != 1 or lean or angle:
            c, a = side / 2, math.radians(angle)
            # output to input: undo the turn, then the slant, then the scale
            m = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
            m = np.array([[1, lean], [0, 1]]) @ m
            m = np.diag([1 / wide, 1 / tall]) @ m
            off = np.array([c, c]) - m @ np.array([c, c])
            image = image.transform(image.size, Image.AFFINE,
                                    (m[0, 0], m[0, 1], off[0], m[1, 0], m[1, 1], off[1]),
                                    Image.NEAREST if crisp else Image.BICUBIC)
        ink = image.getbbox()
        if not ink:
            raise ValueError(f'nothing drawn for {text}')
        return np.asarray(image.crop(ink), float) / 255, n

    def stamp(self, cover, n, cx, cy, warp=None):
        """Place a coverage mask with its centre on (cx, cy) and reduce it to tile pixels.

        warp takes tile coordinates x, y and returns where that point lies on the flat sign.
        """
        h, w = self.solid.shape
        pad = 32
        big = np.zeros(((h + 2 * pad) * n, (w + 2 * pad) * n))
        x = round((cx + pad) * n - cover.shape[1] / 2)
        y = round((cy + pad) * n - cover.shape[0] / 2)
        if n == 1:
            x, y = math.floor((cx + pad) - cover.shape[1] / 2 + 0.5), math.floor((cy + pad) - cover.shape[0] / 2 + 0.5)
        big[y:y + cover.shape[0], x:x + cover.shape[1]] = cover
        if warp:
            yy, xx = np.indices(big.shape) / n - pad
            fx, fy = warp(xx, yy)
            fx, fy = (np.clip(np.nan_to_num((f + pad) * n, nan=0), 0, m - 1).astype(int) for f, m in ((fx, big.shape[1]), (fy, big.shape[0])))
            big = big[fy, fx]
        small = big.reshape(h + 2 * pad, n, w + 2 * pad, n).mean((1, 3))
        inside = small[pad:-pad, pad:-pad]
        if small.sum() - inside.sum() > 0.5:
            raise ValueError('lettering runs off the tile')
        return inside

    def colours(self, cover, fill, noise):
        """A colour for every pixel: a single one, a list from top to bottom, or measured ones."""
        h, w = cover.shape
        rows = np.nonzero(cover.max(1) > 0.05)[0]
        top, tall = rows[0], max(1, rows[-1] - rows[0])
        level = np.clip((np.arange(h) - top) / tall, 0, 1)
        if fill == 'same':
            rel, seen = self.pool
            out = np.zeros((h, w, 3))
            for y in range(h):
                close = seen[np.abs(rel - level[y]) < 0.13]
                if len(close) < 4:
                    close = seen
                pick = close[self.rng.integers(0, len(close), w)]
                out[y] = close.mean(0) * (1 - noise) + pick * noise
            return out
        stops = np.atleast_2d(np.array(fill, float))
        at = np.linspace(0, 1, len(stops)) if len(stops) > 1 else [0]
        out = np.stack([np.interp(level, at, stops[:, i]) for i in range(3)], -1)[:, None].repeat(w, 1)
        grain = self.rng.normal(0, 1, (h, w, 1)) * noise * 18
        return np.clip(out + grain, 0, 255)

    def blend(self, cover, colour, strength=1.0):
        alpha = np.clip(cover, 0, 1)[..., None] * strength
        hole = ~self.solid
        alpha[hole] = (cover[hole, None] > 0.45).astype(float)
        self.rgb = self.rgb * (1 - alpha) + colour * alpha
        drawn = cover > np.where(hole, 0.45, 0.02)
        self.solid |= drawn
        self.changed |= drawn

    def text(self, text, cx, cy, size=12, face='pixel', fill='same', noise=0.5, shadow=None, shade=(20, 20, 20),
             depth=0.85, outline=None, thick=1, corners=False, strength=1.0, sharp=1.35, bold=0, glow=None, tint=None, left=False, warp=None, sunk=None, **form):
        """Draw a line centred on (cx, cy).

        shadow=(dx, dy) or a list of them, painted with shade; outline is a colour around the strokes.
        tint darkens the surface instead of painting it; left puts the left edge at cx.
        sunk=(dark, light) cuts the letters in: dark along the upper left edge inside, light outside the lower right.
        """
        cover, n = self.shape(text, size, face, **form)
        if left:
            cx += cover.shape[1] / n / 2
        cover = self.stamp(cover, n, cx, cy, warp)
        if bold:
            wide = np.maximum(cover, np.pad(cover, ((0, 0), (1, 0)))[:, :-1])
            cover = cover * (1 - bold) + wide * bold
        if n > 1:  # keep edges as hard as the hand-pixelled originals
            cover = np.clip((cover - 0.5) * sharp + 0.5, 0, 1) * (cover > 0.04)
        surface = self.rgb.copy()
        body = cover
        if outline is not None:
            for _ in range(thick):
                p = np.pad(body, 1)
                around = [p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]
                if corners:
                    around += [p[:-2, :-2], p[2:, 2:], p[:-2, 2:], p[2:, :-2]]
                body = np.maximum(body, np.max(around, axis=0))
        if glow is not None:
            colour, spread, power = glow
            halo = np.clip(blur(cover[..., None], spread, spread)[..., 0] * power, 0, 1)
            halo[~self.solid] = 0
            self.blend(halo, np.array(colour, float))
        if shadow:
            for dx, dy in [shadow] if isinstance(shadow[0], (int, float)) else shadow:
                h, w = body.shape
                moved = np.zeros_like(body)
                moved[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = \
                    body[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
                self.blend(moved, np.array(shade, float), depth)
        if outline is not None:
            self.blend(body, self.colours(body, outline, noise * 0.5))
        if sunk:
            lower = np.pad(cover, 1)[:-2, :-2]
            self.blend(np.clip(lower - cover, 0, 1), np.array(sunk[1], float), .7)
        self.blend(cover, self.colours(cover, fill, noise) if tint is None else surface * tint, strength)
        if sunk:
            self.blend(np.clip(cover - np.pad(cover, 1)[:-2, :-2], 0, 1), np.array(sunk[0], float), .85)
        return self

    def small(self, text, cx, cy, fill='same', gap=1, noise=0.3, shadow=None, shade=(20, 20, 20), depth=0.85,
              height=None, outline=None, turn=0):
        """Hand-set characters for labels smaller than any font.

        height picks a set drawn for 6, 7 or 8 rows; turn is a number of quarter turns to the left.
        """
        level = {'#': 1, '+': .5, '.': 0}
        parts = [np.array([[level[c] for c in row] for row in small_glyphs.rows(char, height)], float) for char in text]
        line = np.zeros((max(p.shape[0] for p in parts), sum(p.shape[1] for p in parts) + gap * (len(parts) - 1)))
        x = 0
        for part in parts:
            line[:part.shape[0], x:x + part.shape[1]] = part
            x += part.shape[1] + gap
        line = np.rot90(line, turn)
        x, y = math.floor(cx - line.shape[1] / 2 + 0.5), math.floor(cy - (line.shape[0] / 2 if height else 3.5) + (0.5 if height else 0))
        cover = np.zeros(self.solid.shape)
        cover[y:y + line.shape[0], x:x + line.shape[1]] = line
        if outline is not None:
            p = np.pad(cover, 1)
            self.blend(np.max([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]], axis=0), np.array(outline, float), depth)
        if shadow:
            for dx, dy in [shadow] if isinstance(shadow[0], (int, float)) else shadow:
                self.blend(np.roll(cover, (dy, dx), (0, 1)), np.array(shade, float), depth)
        self.blend(cover, self.colours(cover, fill, noise))
        return self

    def paint(self, box, colour, noise=0.3):
        """Fill a small area with one colour and some grain."""
        area = self.region(box)
        grain = self.rng.normal(0, 18 * noise, area.shape + (1,))
        self.rgb[area] = np.clip(np.array(colour, float) + grain, 0, 255)[area]
        self.solid |= area
        self.changed |= area
        return self

    def scatter(self, area, *colours):
        """Fill a mask with a random mix of colours, the way the brick and plaster tiles are drawn."""
        pick = self.rng.integers(0, len(colours), area.shape)
        self.rgb[area] = np.array(colours, float)[pick][area]
        self.changed |= area
        return self

    def allow(self, *colours):
        """Let the result use palette entries the original tile did not have."""
        for c in colours:
            self.extra.add(int(np.abs(self.palette[:CLEAR] - np.array(c)).sum(-1).argmin()))
        return self

    def result(self):
        """Palette indices; pixels that were not touched keep their original index."""
        used = sorted((set(np.unique(self.indices).tolist()) | self.extra) - {CLEAR})
        table = self.palette[used]
        out = self.indices.copy()
        todo = self.changed & self.solid
        gap = (self.rgb[todo][:, None] - table[None]) * np.array([0.9, 1.1, 0.7])
        out[todo] = np.array(used, np.uint8)[(gap ** 2).sum(-1).argmin(1)]
        out[self.changed & ~self.solid] = CLEAR
        return out
