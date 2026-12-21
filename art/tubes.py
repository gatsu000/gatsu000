"""Pixel artwork for the tube monitors, drawn with the profile's bitmap font."""

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pixel import NN, B, C, D, G, K, N, P, R, V, W, box, label

SIZE = (52, 38)
rng = np.random.default_rng(11)


def blank(color=K):
    return Image.new("RGB", SIZE, color)


def letter(char, fg=W, bg=B, shift=0, tear=0):
    im = blank(bg)
    for y in range(0, 38, 2):
        box(im, 0, y, 52, 1, tuple(int(c * 0.72) for c in Image.new("RGB", (1, 1), bg).getpixel((0, 0))))
    glyph = blank(bg)
    label(glyph, 26, 4, char, K, (6, 4.3), "center", 1)
    mask = np.array(glyph.convert("RGB")).sum(2) == 0
    a = np.array(im)
    a[np.roll(mask, (1, 1), (0, 1))] = 0
    a[mask] = Image.new("RGB", (1, 1), fg).getpixel((0, 0))
    if shift:
        a = np.roll(a, shift, 0)
    if tear:
        a[12:19] = np.roll(a[12:19], tear, 1)
        a[25:28] = np.roll(a[25:28], -tear, 1)
    return Image.fromarray(a)


def static(low=K, high=V):
    a = rng.random((19, 26))
    im = Image.fromarray((a * 255).astype("uint8")).resize(SIZE, NN)
    a = np.array(im)[..., None] / 255
    lo, hi = (np.array(Image.new("RGB", (1, 1), c).getpixel((0, 0))) for c in (low, high))
    return Image.fromarray((lo + (hi - lo) * a**1.6).astype("uint8"))


def cat(state="open"):
    im = blank("#04140a")
    for y in range(0, 38, 3):
        box(im, 0, y, 52, 1, "#0a2a14")
    d = ImageDraw.Draw(im)
    d.polygon([(10, 32), (10, 5), (19, 13), (32, 13), (41, 5), (41, 32), (36, 36), (15, 36)], G)
    if state == "open":
        for x in (17, 30):
            box(im, x, 19, 5, 8, K)
            box(im, x, 19, 2, 3, W)
    elif state == "shut":
        for x in (16, 29):
            box(im, x, 24, 7, 2, K)
    box(im, 24, 28, 4, 2, K)
    for x in (2, 43):
        box(im, x, 25, 7, 1, G)
        box(im, x + 1, 30, 6, 1, G)
    return im


def stop():
    im = blank(B)
    for y in range(4, 34, 3):
        width = int(rng.integers(8, 44)) if y % 9 else 0
        box(im, 4, y, width, 1, W)
    return im


def bars():
    im = blank()
    for i, color in enumerate([W, V, P, G, C, R, B, N]):
        box(im, i * 7, 0, 7, 27, color)
    for i, color in enumerate([N, V, K, B, K, W, K, D]):
        box(im, i * 7, 27, 7, 11, color)
    return im


def test(done):
    im = blank(B)
    box(im, 0, 0, 52, 6, G)
    box(im, 0, 34, 52, 4, R)
    for i in range(done):
        box(im, 3 + (i % 12) * 4, 10 + i // 12 * 6, 3, 4, W)
    return im


def scope(phase):
    im = blank("#04140a")
    for x in range(0, 52, 8):
        box(im, x, 0, 1, 38, "#0c3316")
    for y in range(3, 38, 8):
        box(im, 0, y, 52, 1, "#0c3316")
    for x in range(52):
        y = 18 + 11 * np.sin(x / 6 + phase) * np.sin(x / 17)
        box(im, x, int(y), 1, 3, "#b8ff8a")
    return im


def scroll(offset, fg=G, bg="#04140a"):
    im = blank(bg)
    widths = [30, 18, 38, 0, 24, 40, 12, 33, 27, 0, 36, 20]
    for i in range(10):
        w = widths[(i + offset) % len(widths)]
        box(im, 4, 2 + i * 4, w, 2, fg)
    return im


def word(text, fg, bg, line):
    im = Image.new("RGB", (116, 85), bg)
    for y in range(0, 85, 4):
        box(im, 0, y, 116, 1, line)
    size = (3, 5) if len(text) > 5 else (3.5, 5)
    if fg == W:
        label(im, 59, 27, text, K, size, "center", 1)
    label(im, 57, 25, text, fg, size, "center", 1)
    return im


def strip(cells, path):
    w, h = cells[0].size
    im = Image.new("RGB", (w * len(cells), h))
    for i, cell in enumerate(cells):
        im.paste(cell, (i * w, 0))
    im.resize((im.width * 2, im.height * 2), NN).save(path)
    return len(cells)


def build(folder):
    """Write every strip and a count of the cells in each."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    counts = {}
    for i, char in enumerate("GATSU"):
        cells = [letter(char), letter(char, shift=9), letter(char, tear=5), static(N, W), letter(char, W, C)]
        counts[f"name{i}"] = strip(cells, folder / f"name{i}.png")
    sets = {
        "static": [static() for _ in range(4)],
        "blue": [static(N, P) for _ in range(4)],
        "cat": [cat(), cat("shut")],
        "stop": [stop()],
        "bars": [bars()],
        "test": [test(n) for n in (6, 13, 20, 27, 34, 41, 47, 47)],
        "scope": [scope(i * np.pi / 4) for i in range(8)],
        "scroll": [scroll(i) for i in range(12)],
        "off": [blank("#05060f")],
        "repos": [word("REPOS", W, B, "#0a0b8a")],
        "stars": [word("STARS", K, G, "#3f9a1c")],
        "source": [word("SOURCE", W, R, "#a02420")],
    }
    for name, cells in sets.items():
        counts[name] = strip(cells, folder / f"{name}.png")
    (folder / "cells.json").write_text(json.dumps(counts))


if __name__ == "__main__":
    build(sys.argv[1])
