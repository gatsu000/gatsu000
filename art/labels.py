"""Pixel art for the eight cartridge labels."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pixel import NN, B, C, D, G, K, N, P, R, V, W, box, label

SIZE = (64, 62)


def sheet(bg, band, text, ink, lines=None):
    im = Image.new("RGB", SIZE, bg)
    box(im, 0, 43 if not lines else 38, 64, 24, band)
    if lines:
        for i, line in enumerate(lines):
            label(im, 32, 41 + 10 * i, line, ink, (1.5, 1.25), "center", 1)
    else:
        size = (1.6, 2) if len(text) > 5 else (2, 2)
        label(im, 32, 46, text, ink, size, "center", 1)
    return im, ImageDraw.Draw(im)


def linux():
    im, d = sheet(P, W, "LINUX", K)
    d.ellipse((18, 14, 46, 44), K)
    d.ellipse((21, 2, 43, 26), K)
    d.ellipse((23, 18, 41, 42), W)
    for x in (25, 33):
        d.ellipse((x, 8, x + 6, 16), W)
        box(im, x + 2, 11, 3, 4, K)
    d.polygon([(27, 17), (37, 17), (32, 22)], R)
    box(im, 0, 43, 64, 24, W)
    d.ellipse((17, 38, 30, 44), R)
    d.ellipse((34, 38, 47, 44), R)
    label(im, 32, 47, "LINUX", K, (2, 2), "center", 1)
    return im


def git():
    im, d = sheet(R, K, "GIT", W)
    d.polygon([(32, 1), (52, 21), (32, 41), (12, 21)], W)
    d.line([(26, 9), (39, 22)], R, 3)
    d.line([(32, 16), (32, 32)], R, 3)
    for x, y in ((32, 15), (40, 23), (32, 32)):
        d.ellipse((x - 3, y - 3, x + 3, y + 3), R)
    return im


def bash():
    im, _ = sheet(K, G, "BASH", K)
    for i in range(9):
        box(im, 13 + 2 * (4 - abs(i - 4)), 9 + 3 * i, 6, 3, G)
    box(im, 32, 32, 18, 5, "#a4f07a")
    return im


def python():
    im, d = sheet(N, V, "PYTHON", K)
    for flip, color, eye in ((0, P, W), (1, G, K)):
        part = Image.new("RGBA", SIZE)
        q = ImageDraw.Draw(part)
        q.rounded_rectangle((23, 3, 40, 19), 4, color)
        q.rounded_rectangle((13, 13, 32, 29), 4, color)
        q.rectangle((23, 13, 40, 20), color)
        q.rectangle((23, 11, 31, 12), N)
        q.rectangle((26, 6, 28, 8), eye)
        if flip:
            part = part.rotate(180, center=(32, 21.5))
            part = part.transform(SIZE, Image.Transform.AFFINE, (1, 0, -1, 0, 1, 0))
        im.paste(part, (0, 0), part)
    return im


def source():
    im, d = sheet(G, K, "", G, ("OPEN", "SOURCE"))
    d.ellipse((16, 3, 48, 35), K)
    d.ellipse((26, 13, 38, 25), G)
    d.polygon([(32, 19), (25, 36), (39, 36)], G)
    return im


def kde():
    im, d = sheet(C, W, "KDE", B)
    for i in range(8):
        a = i * math.pi / 4
        x, y = 32 + 16 * math.cos(a), 21 + 16 * math.sin(a)
        d.rectangle((x - 4, y - 4, x + 4, y + 4), W)
    d.ellipse((17, 6, 47, 36), W)
    d.ellipse((21, 10, 43, 32), C)
    label(im, 32, 14, "K", W, 2, "center", 1)
    return im


def science():
    im, d = sheet(V, B, "CS", W)
    nodes = {1: (32, 6), 2: (18, 20), 3: (46, 20), 4: (9, 35), 5: (26, 35), 6: (39, 35), 7: (55, 35)}
    for i in range(2, 8):
        d.line([nodes[i // 2], nodes[i]], K, 2)
    for i, (x, y) in nodes.items():
        d.ellipse((x - 5, y - 5, x + 5, y + 5), K)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), {1: R, 2: G, 5: G}.get(i, W))
    return im


def terry():
    """Terry Davis: cropped greying hair, heavy brows, stubble, wide grin and a blue polo shirt."""
    im, d = sheet(R, W, "TERRY", K)
    # Shirt, neck and collar.
    d.polygon([(6, 43), (9, 38), (23, 34), (41, 34), (55, 38), (58, 43)], C, K)
    d.polygon([(25, 30), (39, 30), (39, 37), (32, 42), (25, 37)], P)
    for side in (-1, 1):
        d.polygon([(32 + side * 8, 33), (32 + side * 13, 37), (32 + side * 7, 41), (32 + side * 2, 42)], C, K)
    # Ears, hair and the long face with its high forehead.
    for x in (15, 45):
        d.rounded_rectangle((x, 15, x + 4, 24), 2, V, K)
    d.polygon([(18, 19), (17, 9), (20, 4), (26, 1), (38, 1), (44, 4), (47, 9), (46, 19)], D, K)
    for x, y in ((23, 4), (27, 3), (31, 3), (35, 3), (39, 4)):
        box(im, x, y, 2, 1, P)
    d.polygon(
        [(20, 17), (21, 8), (25, 9), (28, 6), (37, 6), (40, 9), (43, 8), (44, 17), (44, 26), (41, 33), (36, 37)]
        + [(28, 37), (23, 33), (20, 26)],
        V,
    )
    d.line([(20, 18), (20, 26), (23, 33), (28, 37), (36, 37), (41, 33), (44, 26), (44, 18)], K)
    # Stubble around the grin, then the shaded cheek.
    d.polygon([(22, 28), (27, 25), (37, 25), (42, 28), (40, 33), (36, 36), (28, 36), (24, 33)], P)
    d.line([(43, 11), (43, 26)], P)
    # Straight heavy brows over dark eyes.
    for side in (-1, 1):
        x = 32 + side * 6
        box(im, x - 4 + (side > 0), 13, 8, 2, K)
        box(im, x + (4 if side > 0 else -5), 14, 2, 2, K)
        box(im, x - 2, 17, 5, 3, W)
        box(im, x - 1, 17, 3, 3, K)
        box(im, x - 2, 21, 5, 1, P)
    # Nose and grin.
    d.line([(34, 16), (35, 22)], P)
    box(im, 30, 23, 6, 1, K)
    d.polygon([(25, 26), (39, 26), (36, 32), (28, 32)], K)
    box(im, 27, 27, 11, 3, W)
    box(im, 29, 30, 7, 1, W)
    box(im, 0, 43, 64, 1, W)
    return im


LABELS = {
    "linux": linux,
    "git": git,
    "bash": bash,
    "python": python,
    "source": source,
    "kde": kde,
    "cs": science,
    "terry": terry,
}


def build(folder):
    for name, make in LABELS.items():
        make().resize((SIZE[0] * 2, SIZE[1] * 2), NN).save(Path(folder) / f"label-{name}.png")


if __name__ == "__main__":
    build(sys.argv[1])
