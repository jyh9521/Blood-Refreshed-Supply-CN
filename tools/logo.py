"""Redraw the menu logo (gfx/logo.png) with the Chinese title, in the wet red of the original."""
import numpy as np
from PIL import Image

from artwork import blur, Canvas

LINES = [('血祭', 27, 20, 542, 158), ('鲜血焕新', 27, 193, 540, 73)]  # text, left, top, width, height
FACE = 'black'
# Drips hanging from the original letters: left, top, right, bottom, then where the top centre goes
DRIPS = [((98, 264, 114, 292), 92, 263), ((304, 262, 322, 293), 318, 262), ((432, 263, 445, 285), 442, 262),
         ((360, 172, 376, 193), 205, 175), ((360, 172, 376, 193), 395, 176)]


def outline(text, width, height, faces):
    """Letters stretched to fill a box, as heavy as the English ones."""
    pen = Canvas(np.zeros((1, 1), np.uint8), np.zeros((256, 3)), faces, 0)
    cells, gap = [], round(height * .05)
    each = (width - gap * (len(text) - 1)) / len(text)
    for char in text:
        cover, _ = pen.shape(char, 60, FACE)
        cells.append(np.asarray(Image.fromarray((cover * 255).astype(np.uint8)).resize((round(each), height), Image.LANCZOS)))
    sheet = np.zeros((height, width))
    for i, cell in enumerate(cells):
        x = min(round(i * (each + gap)), width - cell.shape[1])
        sheet[:, x:x + cell.shape[1]] = cell
    return sheet / 255


def redraw(image, faces, seed=1997):
    source = np.asarray(image.convert('RGBA')).astype(float)
    h, w = source.shape[:2]
    cover = np.zeros((h, w))
    for text, x, y, width, height in LINES:
        cover[y:y + height, x:x + width] = outline(text, width, height, faces)
    # round the corners the way liquid does
    soft = blur(cover[..., None], 1.6, 1.6)[..., 0]
    cover = np.clip((soft - .5) * 2.2 + .5, 0, 1)

    # surface: patches from inside the L and the B, blended at their borders
    rng = np.random.default_rng(seed)
    size, step = 28, 14
    ramp = np.minimum(np.arange(size) + 1, size - np.arange(size)) ** 2.0
    feather = np.outer(ramp, ramp)[..., None]
    skin, weight = np.zeros((h + size, w + size, 3)), np.zeros((h + size, w + size, 1))
    for y in range(0, h, step):
        for x in range(0, w, step):
            sx, sy = rng.integers(148, 190 - size), rng.integers(32, 165 - size)
            skin[y:y + size, x:x + size] += source[sy:sy + size, sx:sx + size, :3] * feather
            weight[y:y + size, x:x + size] += feather
    skin = (skin / np.maximum(weight, 1e-6))[:h, :w]

    # rim: dark all round, a thin wet highlight on the lower left edges
    field = blur(cover[..., None], 1.5, 1.5)[..., 0]
    gy, gx = np.gradient(field)
    lit = np.clip((gx - gy) * 3.2, -1, 1)[..., None]
    rim = np.clip((cover - field) * 2, 0, 1)[..., None]
    rgb = skin * (1 - .35 * rim) + np.maximum(lit, 0) * np.array([110, 25, 22]) + np.minimum(lit, 0) * np.array([95, 0, 0])
    glint = (rng.random((h, w)) < .012) & (lit[..., 0] > .55) & (cover > .8)
    glint = blur(glint[..., None].astype(float), .8, .8) * 4
    rgb = rgb + np.clip(glint, 0, 1) * np.array([80, 170, 165])
    out = np.dstack([np.clip(rgb, 0, 255), cover * 255])

    for (x0, y0, x1, y1), cx, top in DRIPS:
        piece = source[y0:y1, x0:x1].copy()
        left = cx - (x1 - x0) // 2
        spot = out[top:top + y1 - y0, left:left + x1 - x0]
        fade = np.clip((np.arange(y1 - y0) + 1) / 4, 0, 1)[:, None]
        a, b = piece[..., 3] / 255 * fade, spot[..., 3] / 255
        total = a + b * (1 - a)
        mixed = (piece[..., :3] * a[..., None] + spot[..., :3] * (b * (1 - a))[..., None]) / np.maximum(total, 1e-6)[..., None]
        spot[..., :3], spot[..., 3] = mixed, total * 255
    return Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8), 'RGBA')
