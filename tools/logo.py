"""Redraw the logo on the start-up screen (gfx/logo.png) with the Chinese title, in the wet red of the original."""
import numpy as np
from PIL import Image

from artwork import blur, Canvas

# text, left, top, width, height, then its drips: x, where it leaves the stroke, length, thickness.
# A drip starts a little inside the stroke. The long ones run over the line below, as in the original.
LINES = [
    ('鲜血焕新', 27, 193, 540, 73, [(47, 260, 17, 5), (124, 263, 34, 6), (187, 263, 13, 5), (279, 263, 25, 6),
                                 (313, 260, 38, 6), (459, 262, 20, 5), (546, 263, 32, 6)]),
    ('血祭', 27, 20, 542, 158, [(43, 175, 15, 6), (136, 175, 21, 6), (259, 175, 47, 8), (272, 175, 13, 5),
                              (346, 170, 20, 6), (399, 174, 24, 6), (516, 171, 58, 8)]),
]
FACE = 'black'
FINE = 3  # the outlines are worked out this many times larger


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


def drips(shape, runs):
    """Runs of blood: narrower as they fall, with a round bead at the end."""
    y, x = (np.mgrid[:shape[0], :shape[1]] + .5) / FINE
    cover = np.zeros(shape)
    for at, top, length, thick in runs:
        bead = thick * .5
        end = top + length - bead
        fall = np.clip((y - top) / (end - top), 0, 1)
        middle = at + np.sin(fall * 2.6 + at) * thick * .1
        half = thick * (.46 - .2 * fall ** .7)
        run = np.where((y >= top - 3) & (y <= end), half - abs(x - middle), -9)
        tip = at + np.sin(2.6 + at) * thick * .1
        drop = bead - np.hypot(x - tip, (y - end) * np.where(y < end, .55, 1))
        cover = np.maximum(cover, np.clip(np.maximum(run, drop) * FINE + .5, 0, 1))
    return cover


def smooth(field, radius):
    return blur(field[..., None], radius * FINE, radius * FINE)[..., 0]


def shrink(field):
    h, w = field.shape
    return field.reshape(h // FINE, FINE, w // FINE, FINE).mean((1, 3))


def letters(line, shape, faces):
    """Cover of one line together with its drips, and how close each pixel is to a drip."""
    text, x, y, width, height, runs = line
    cover = np.zeros((shape[0] * FINE, shape[1] * FINE))
    box = slice(y * FINE, (y + height) * FINE), slice(x * FINE, (x + width) * FINE)
    cover[box] = outline(text, width * FINE, height * FINE, faces)
    # round the corners the way liquid does
    cover = np.clip((smooth(cover, 1.6) - .5) * 6 + .5, 0, 1)
    run = drips(cover.shape, runs)
    near = smooth(run, 2.6)
    # blood gathers where a drip leaves the stroke, so the two outlines flow into each other
    joined = np.clip((smooth(cover, 2.6) + near * 1.25 - .5) * 12 + .5, 0, 1) * (near > .015)
    return shrink(np.maximum(np.maximum(cover, run), joined)), shrink(smooth(run, 4))


def redraw(image, faces, seed=1997):
    source = np.asarray(image.convert('RGBA')).astype(float)
    h, w = source.shape[:2]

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

    color, alpha = np.zeros((h, w, 3)), np.zeros((h, w, 1))
    for line in LINES:
        cover, near = letters(line, (h, w), faces)
        # rim: dark all round, a thin wet highlight on the lower left edges
        field = blur(cover[..., None], 1.5, 1.5)[..., 0]
        gy, gx = np.gradient(field)
        lit = np.clip((gx - gy) * 3.2, -1, 1)[..., None]
        rim = np.clip((cover - field) * 2, 0, 1)[..., None]
        rgb = skin * (1 - .35 * rim) + np.maximum(lit, 0) * np.array([110, 25, 22]) + np.minimum(lit, 0) * np.array([95, 0, 0])
        # the edge shines where the blood is running
        shine = np.clip((lit[..., 0] - .45) * 2.2, 0, 1) * np.clip(near * 5 - .25, 0, 1) * (cover > .6)
        rgb = rgb + shine[..., None] * np.array([90, 170, 165])
        over = cover[..., None]
        total = over + alpha * (1 - over)
        color = (np.clip(rgb, 0, 255) * over + color * alpha * (1 - over)) / np.maximum(total, 1e-6)
        alpha = total
    out = np.dstack([color, alpha * 255])
    return Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8), 'RGBA')
