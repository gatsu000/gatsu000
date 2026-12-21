"""Pixel art for the eight cartridge labels."""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pixel import NN, B, C, G, K, N, P, R, V, W, box, label

SIZE = (64, 62)


def sheet(bg, band, text, ink, lines=None):
    im = Image.new("RGB", SIZE, bg)
    box(im, 0, 43 if not lines else 38, 64, 24, band)
    if lines:
        for i, line in enumerate(lines):
            label(im, 32, 41 + 10 * i, line, ink, (1.5, 1.25), "center", 1)
    else:
        size = (1.6, 2) if len(text) > 5 else (2, 2)
        label(im, 32, 46, text, ink, size, "center", text != "DOCKER")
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


def docker():
    im, d = sheet(W, C, "DOCKER", W)
    for y, xs in ((3, (27,)), (10, (13, 20, 27)), (17, (6, 13, 20, 27, 34))):
        for x in xs:
            box(im, x, y, 6, 6, B)
    d.polygon(
        [
            (3, 25),
            (45, 25),
            (49, 21),
            (47, 13),
            (53, 18),
            (59, 19),
            (55, 26),
            (49, 28),
            (42, 37),
            (30, 41),
            (15, 41),
            (6, 35),
        ],
        B,
    )
    box(im, 14, 29, 3, 3, W)
    return im


LABELS = {
    "linux": linux,
    "git": git,
    "bash": bash,
    "python": python,
    "source": source,
    "kde": kde,
    "cs": science,
    "docker": docker,
}


def build(folder):
    for name, make in LABELS.items():
        make().resize((SIZE[0] * 2, SIZE[1] * 2), NN).save(Path(folder) / f"label-{name}.png")


if __name__ == "__main__":
    build(sys.argv[1])
