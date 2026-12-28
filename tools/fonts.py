"""Add Chinese glyphs to the game's bitmap (kfont) and vector (TrueType) fonts.

The original Latin glyphs are kept. Bitmap fonts are laid out again on one larger
square sheet; a smaller scale keeps every glyph at its on-screen size.
"""
import io
import re

import numpy as np
from fontTools import subset
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROW = re.compile(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(-?\d+)')
GAP = 1


def parse_kfont(text):
    """Return (scale, padwidth, {code: (x, y, width, height, offset)})."""
    scale = re.search(r'(?m)^scale\s+([\d.]+)', text)
    pad = re.search(r'(?m)^padwidth\s+([\d.]+)', text)
    glyphs = {}
    for line in text[text.index('mapchar'):].splitlines():
        m = ROW.match(line)
        if m:
            code, *box = map(int, m.groups())
            glyphs[code] = tuple(box)
    return float(scale[1]) if scale else 1.0, float(pad[1]) if pad else 0.0, glyphs


def load_face(path, size, weight=None):
    face = ImageFont.truetype(str(path), round(size))
    if weight:
        face.set_variation_by_axes([weight])
    return face


def draw_mask(face, char, size, middle, sharp=False):
    """White character on black, centred across the cell and on the row `middle`."""
    image = Image.new('L', size, 0)
    pen = ImageDraw.Draw(image)
    if sharp:
        pen.fontmode = '1'
    # CJK fonts place the em box from 0.88 above to 0.12 below the baseline
    x = (size[0] - face.getlength(char)) / 2
    y = middle + 0.38 * face.size
    pen.text((round(x) if sharp else x, round(y) if sharp else y), char, font=face, fill=255, anchor='ls')
    return image


def painted(mask, under, light, dark=(0, 0, 0)):
    """`light` where the mask is, over `dark` where `under` is, as straight-alpha RGBA."""
    top = np.asarray(mask, np.float32)[..., None] / 255
    low = np.asarray(under, np.float32)[..., None] / 255
    alpha = top + low * (1 - top)
    rgb = (np.asarray(light, np.float32) * top + np.asarray(dark, np.float32) * low * (1 - top))
    rgb = np.where(alpha > 0, rgb / np.maximum(alpha, 1e-6), np.asarray(light, np.float32))
    return Image.fromarray(np.dstack([rgb, alpha * 255]).round().clip(0, 255).astype('uint8'), 'RGBA')


def render(face, char, size, spec):
    sub = spec['sub']
    middle = spec['middle'] * sub
    style = spec['style']
    if style == 'pixel':
        mask = draw_mask(face, char, size, middle, sharp=True)
        return painted(mask, mask.filter(ImageFilter.MaxFilter(3)), (255, 255, 255))
    mask = draw_mask(face, char, size, middle)
    none = Image.new('L', size, 0)
    if style == 'flat':
        return painted(mask, none, (255, 255, 255))
    if style == 'shadow':
        under = none.copy()
        under.paste(mask, (-round(sub * 0.75), round(sub * 0.75)))
        return painted(mask, under, (255, 255, 255))
    # the original capitals run from grey at the top to white two thirds of the way down
    rows = np.clip(np.arange(size[1]) / (size[1] * 0.62), 0, 1)
    grey = 84 + (255 - 84) * rows ** 1.3
    return painted(mask, none, np.repeat(grey[:, None, None], 3, 2) * np.ones((1, size[0], 1)))


def build_kfont(name, text, atlas, chars, spec, face_path):
    old_scale, pad, old = parse_kfont(text)
    sub = spec['sub']
    zoom = round(old_scale * sub)
    side = spec['atlas']
    sheet = Image.new('RGBA', (side, side), (255, 255, 255, 0))
    pos = [GAP, GAP, 0]

    def place(image):
        x, y, tall = pos
        if x + image.width + GAP > side:
            x, y, tall = GAP, y + tall + GAP, 0
        if y + image.height + GAP > side:
            raise ValueError(f'{name}: the sheet is full')
        sheet.paste(image, (x, y))
        pos[:] = [x + image.width + GAP, y, max(tall, image.height)]
        return x, y

    rows, seen = {}, {}
    atlas = atlas.convert('RGBA')
    for code, (x, y, w, h, off) in sorted(old.items()):
        if (x, y, w, h) not in seen:
            part = atlas.crop((x, y, x + w, y + h)).resize((w * zoom, h * zoom), Image.NEAREST)
            seen[x, y, w, h] = place(part) + part.size
        rows[code] = seen[x, y, w, h] + (off * zoom,)
    height, offset = old[ord('A')][3], old[ord('A')][4]
    face = load_face(face_path, spec['em'] * sub, spec.get('weight'))
    for char in sorted(chars):
        if ord(char) not in old:
            image = render(face, char, (spec['width'] * sub, height * sub), spec)
            rows[ord(char)] = place(image) + image.size + (offset * zoom,)

    head = [f'texture "fonts/{name}.png"', f'padwidth {pad * zoom:g}']
    if zoom != 1:
        # line spacing is multiplied by scale twice, so the original cell height needs zoom squared
        head += [f'scale {1 / zoom:g}', f'lineheight {height * zoom * zoom}', 'filter linear']
    body = [f'\t{c} {x} {y} {w} {h} {o}' for c, (x, y, w, h, o) in sorted(rows.items())]
    return '\n'.join(head + ['unicode', 'mapchar', '{'] + body + ['}', '']), sheet


def chinese_source(path, chars, weight):
    """A static font holding only the wanted characters at one weight."""
    font = TTFont(path)
    options = subset.Options(layout_features=[], name_IDs=[], notdef_outline=True, hinting=False)
    cut = subset.Subsetter(options)
    cut.populate(text=''.join(sorted(chars)))
    cut.subset(font)
    if 'fvar' in font:
        font = instancer.instantiateVariableFont(font, {'wght': weight})
    return font


def merge_ttf(data, source, chars, scale, replace=''):
    """Copy outlines from source into the font in data: missing characters and those in replace."""
    font = TTFont(io.BytesIO(data), recalcTimestamp=False)
    have, theirs = font.getBestCmap(), source.getBestCmap()
    glyphs, order = source.getGlyphSet(), font.getGlyphOrder()
    ratio = font['head'].unitsPerEm / source['head'].unitsPerEm * scale
    added = {}
    for char in sorted(chars):
        code = ord(char)
        if code in have and char not in replace:
            continue
        pen = TTGlyphPen(None)
        glyphs[theirs[code]].draw(TransformPen(pen, (ratio, 0, 0, ratio, 0, 0)))
        name = f'uni{code:04X}'
        if name in order:
            name += '.cjk'
        glyph = pen.glyph(round=lambda v: int(v + 0.5) if v >= 0 else -int(-v + 0.5))
        font['glyf'][name] = glyph
        glyph.recalcBounds(font['glyf'])
        font['hmtx'][name] = (round(source['hmtx'][theirs[code]][0] * ratio), getattr(glyph, 'xMin', 0) or 0)
        added[code] = name
    for table in font['cmap'].tables:
        if table.isUnicode() and table.format in (4, 12):
            table.cmap.update(added)
    if not any(t.isUnicode() and t.format in (4, 12) for t in font['cmap'].tables):
        raise ValueError('no usable character map')
    for tag in ('hdmx', 'VDMX', 'LTSH', 'DSIG'):  # per-glyph caches that no longer match
        if tag in font:
            del font[tag]
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()
